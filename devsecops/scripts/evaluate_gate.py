#!/usr/bin/env python3
"""Orquestador y validador del Quality Gate para GitHub Actions <-> n8n.

Responsabilidades:
1. Empaquetar metadatos del PR, diff, archivos modificados y resultados de
   Semgrep, Gitleaks y pip-audit (redactando secretos antes de enviarlos).
2. Invocar el webhook autenticado de n8n (si N8N_WEBHOOK_URL está configurado).
3. Validar estrictamente el JSON devuelto contra el contrato de review_output.schema.json.
4. Aplicar la regla determinista de Quality Gate (fail-closed ante critical/high o error).
5. Generar el reporte JSON y el comentario Markdown para el Pull Request.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

VALID_SEVERITIES = {"critical", "high", "medium", "low"}
VALID_CATEGORIES = {"owasp", "secret", "dependency"}
VALID_DECISIONS = {"BLOCK", "PASS_WITH_MANUAL_APPROVAL"}
MAX_DIFF_CHARS = 60_000
COMMENT_MARKER = "<!-- vulnstore-devsecops-review -->"


def load_json_file(path: Path | None, default: Any) -> Any:
    if path is None or not path.exists():
        return default
    raw = path.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return default


def redact_secret(value: str) -> str:
    if not value:
        return "****"
    clean = value.strip()
    if len(clean) <= 8:
        return "****"
    return f"{clean[:4]}****{clean[-2:]}"


def normalize_semgrep(raw: Any) -> list[dict[str, Any]]:
    results = raw.get("results", []) if isinstance(raw, dict) else []
    normalized = []
    for item in results:
        extra = item.get("extra", {}) or {}
        start = item.get("start", {}) or {}
        end = item.get("end", {}) or {}
        metadata = extra.get("metadata", {}) or {}
        normalized.append(
            {
                "rule_id": str(item.get("check_id", "semgrep-rule")),
                "path": str(item.get("path", "")),
                "start_line": int(start.get("line", 0) or 0),
                "end_line": int(end.get("line", 0) or 0),
                "severity": str(extra.get("severity", "WARNING")).upper(),
                "message": str(extra.get("message", "")),
                "owasp": metadata.get("owasp", []),
                "cwe": metadata.get("cwe", []),
                "lines": str(extra.get("lines", ""))[:500],
            }
        )
    return normalized


def normalize_gitleaks(raw: Any) -> list[dict[str, Any]]:
    items = raw if isinstance(raw, list) else []
    normalized = []
    for item in items:
        if not isinstance(item, dict):
            continue
        normalized.append(
            {
                "rule_id": str(item.get("RuleID", item.get("rule_id", "gitleaks-rule"))),
                "description": str(item.get("Description", "")),
                "file": str(item.get("File", item.get("file", ""))),
                "start_line": int(item.get("StartLine", item.get("start_line", 0)) or 0),
                "commit": str(item.get("Commit", ""))[:12],
                "match_redacted": redact_secret(str(item.get("Secret", item.get("Match", "")))),
                "entropy": item.get("Entropy"),
            }
        )
    return normalized


def normalize_pip_audit(raw: Any) -> list[dict[str, Any]]:
    deps = raw.get("dependencies", []) if isinstance(raw, dict) else []
    normalized = []
    seen: set[tuple[str, str, str]] = set()
    for dep in deps:
        if not isinstance(dep, dict):
            continue
        pkg = str(dep.get("name", ""))
        ver = str(dep.get("version", ""))
        vulns = dep.get("vulns") or []
        for vuln in vulns:
            vid = str(vuln.get("id", ""))
            key = (pkg.lower(), ver, vid)
            if key in seen:
                continue
            seen.add(key)
            normalized.append(
                {
                    "package": pkg,
                    "version": ver,
                    "vuln_id": vid,
                    "aliases": vuln.get("aliases", []),
                    "fix_versions": vuln.get("fix_versions", []),
                    "description": str(vuln.get("description", ""))[:600],
                }
            )
    return normalized


def validate_report_schema(report: Any) -> tuple[bool, list[str]]:
    """Valida el contrato estricto equivalente a devsecops/schemas/review_output.schema.json."""
    errors: list[str] = []
    if not isinstance(report, dict):
        return False, ["El reporte raíz debe ser un objeto JSON."]

    if report.get("schema_version") != "1.0":
        errors.append("schema_version debe ser '1.0'.")
    if report.get("gate_decision") not in VALID_DECISIONS:
        errors.append(f"gate_decision inválido: {report.get('gate_decision')!r}.")
    if report.get("requires_manual_approval") is not True:
        errors.append("requires_manual_approval debe ser booleano true.")
    if not isinstance(report.get("summary"), str) or not report["summary"].strip():
        errors.append("summary debe ser una cadena no vacía.")

    findings = report.get("findings")
    if not isinstance(findings, list):
        errors.append("findings debe ser un arreglo.")
    else:
        for idx, f in enumerate(findings):
            prefix = f"findings[{idx}]"
            if not isinstance(f, dict):
                errors.append(f"{prefix} debe ser un objeto.")
                continue
            if f.get("severity") not in VALID_SEVERITIES:
                errors.append(f"{prefix}.severity inválido: {f.get('severity')!r}.")
            if f.get("category") not in VALID_CATEGORIES:
                errors.append(f"{prefix}.category inválido: {f.get('category')!r}.")
            conf = f.get("confidence")
            if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not (0.0 <= float(conf) <= 1.0):
                errors.append(f"{prefix}.confidence debe ser un número en [0.0, 1.0].")
            evidence = f.get("evidence")
            if (
                not isinstance(evidence, list)
                or len(evidence) == 0
                or not all(isinstance(e, str) and e.strip() for e in evidence)
            ):
                errors.append(f"{prefix}.evidence debe ser una lista no vacía de cadenas.")
            fix = f.get("suggested_fix")
            if not isinstance(fix, str) or not fix.strip():
                errors.append(f"{prefix}.suggested_fix debe ser una cadena no vacía.")
            if f.get("requires_approval") is not True:
                errors.append(f"{prefix}.requires_approval debe ser booleano true.")

    fps = report.get("false_positives_filtered")
    if not isinstance(fps, list):
        errors.append("false_positives_filtered debe ser un arreglo.")
    else:
        for idx, fp in enumerate(fps):
            if not isinstance(fp, dict):
                errors.append(f"false_positives_filtered[{idx}] debe ser un objeto.")
                continue
            if not isinstance(fp.get("scanner"), str) or not fp["scanner"].strip():
                errors.append(f"false_positives_filtered[{idx}].scanner requerido.")
            if not isinstance(fp.get("reason"), str) or not fp["reason"].strip():
                errors.append(f"false_positives_filtered[{idx}].reason requerido.")

    metrics = report.get("metrics")
    if not isinstance(metrics, dict):
        errors.append("metrics debe ser un objeto.")
    else:
        for key in (
            "raw_scanner_findings",
            "confirmed_findings",
            "critical_high_findings",
            "false_positives_filtered",
            "duration_ms",
        ):
            val = metrics.get(key)
            if isinstance(val, bool) or not isinstance(val, int) or val < 0:
                errors.append(f"metrics.{key} debe ser un entero >= 0.")
        if "estimated_cost_usd" in metrics:
            cost = metrics["estimated_cost_usd"]
            if (
                isinstance(cost, bool)
                or not isinstance(cost, (int, float))
                or not math.isfinite(float(cost))
                or float(cost) < 0
            ):
                errors.append("metrics.estimated_cost_usd debe ser un número >= 0.")

    return len(errors) == 0, errors


def build_deterministic_report(
    payload: dict[str, Any],
    reason: str,
    fail_closed_error: bool,
    duration_ms: int,
) -> dict[str, Any]:
    """Construye un reporte determinista compatible con el schema si n8n no está disponible."""
    scanners = payload["scanners"]
    findings: list[dict[str, Any]] = []

    for item in scanners["semgrep"]:
        sev_map = {"ERROR": "high", "WARNING": "medium", "INFO": "low"}
        sev = sev_map.get(item["severity"], "medium")
        findings.append(
            {
                "title": f"Semgrep: {item['rule_id']}",
                "owasp_reference": ", ".join(item.get("owasp") or []) or "OWASP Top 10",
                "severity": sev,
                "category": "owasp",
                "confidence": 0.85,
                "evidence": [
                    f"{item['path']}:{item['start_line']}",
                    f"semgrep: {item['rule_id']} ({item['message']})",
                ],
                "suggested_fix": (
                    "Revisa la regla de Semgrep indicada y aplica el patrón seguro OWASP "
                    "(parametrización ORM, escape Jinja2, validación de propietario o CSRFProtect)."
                ),
                "requires_approval": True,
            }
        )

    for item in scanners["gitleaks"]:
        findings.append(
            {
                "title": f"Secreto expuesto ({item['rule_id']})",
                "owasp_reference": "OWASP A02:2021 - Cryptographic Failures",
                "severity": "critical",
                "category": "secret",
                "confidence": 0.95,
                "evidence": [
                    f"{item['file']}:{item['start_line']}",
                    f"gitleaks: {item['rule_id']} (valor redactado: {item['match_redacted']})",
                ],
                "suggested_fix": (
                    "Elimina el secreto literal del código fuente, rota la credencial si fue real "
                    "y lee la configuración mediante variables de entorno (os.getenv)."
                ),
                "requires_approval": True,
            }
        )

    for item in scanners["pip_audit"]:
        fixes = ", ".join(item.get("fix_versions") or []) or "última versión parcheada"
        aliases = ", ".join(item.get("aliases") or [])
        ref = f"{item['vuln_id']} ({aliases})" if aliases else item["vuln_id"]
        findings.append(
            {
                "title": f"Dependencia vulnerable: {item['package']}=={item['version']}",
                "owasp_reference": "OWASP A06:2021 - Vulnerable and Outdated Components",
                "severity": "high",
                "category": "dependency",
                "confidence": 0.95,
                "evidence": [
                    f"requirements.txt ({item['package']}=={item['version']})",
                    f"pip-audit: {ref}",
                ],
                "suggested_fix": f"Actualiza `{item['package']}` en `requirements.txt` a una versión corregida ({fixes}).",
                "requires_approval": True,
            }
        )

    crit_high = sum(1 for f in findings if f["severity"] in ("critical", "high"))
    decision = "BLOCK" if (crit_high > 0 or fail_closed_error) else "PASS_WITH_MANUAL_APPROVAL"
    raw_total = len(scanners["semgrep"]) + len(scanners["gitleaks"]) + len(scanners["pip_audit"])

    return {
        "schema_version": "1.0",
        "repo": payload["pr"]["repo"],
        "pr_number": payload["pr"]["number"],
        "base_sha": payload["pr"]["base_sha"],
        "head_sha": payload["pr"]["head_sha"],
        "gate_decision": decision,
        "requires_manual_approval": True,
        "summary": reason,
        "findings": findings,
        "false_positives_filtered": [],
        "metrics": {
            "raw_scanner_findings": raw_total,
            "confirmed_findings": len(findings),
            "critical_high_findings": crit_high,
            "false_positives_filtered": 0,
            "duration_ms": duration_ms,
            "estimated_cost_usd": 0.0,
        },
        "comment_posted_by_n8n": False,
    }


def call_n8n_webhook(url: str, secret: str, payload: dict[str, Any], timeout: int) -> dict[str, Any]:
    if not url.startswith(("https://", "http://")):
        raise ValueError("N8N_WEBHOOK_URL debe iniciar con https:// o http://")
    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "vulnstore-github-actions-gate/1.0",
    }
    if secret:
        headers["X-Webhook-Secret"] = secret
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", errors="replace")
        parsed = json.loads(body)
        if isinstance(parsed, list) and parsed:
            parsed = parsed[0]
        if not isinstance(parsed, dict):
            raise ValueError("La respuesta de n8n no es un objeto JSON.")
        return parsed


def _escape_table_cell(value: str) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def _extract_location(evidence: list[str]) -> str:
    if not evidence:
        return "N/A"
    first = str(evidence[0]).strip()
    return first[:80] if first else "N/A"


def render_pr_comment(report: dict[str, Any], mode_label: str, validation_errors: list[str]) -> str:
    """Genera un comentario Markdown formal, sin emojis y orientado a entornos empresariales."""
    blocked = report["gate_decision"] == "BLOCK"
    status_label = "BLOQUEADO" if blocked else "APROBADO (PENDIENTE REVISION MANUAL)"
    metrics = report["metrics"]
    findings = report["findings"]

    sev_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for f in findings:
        sev = f.get("severity", "low")
        if sev in sev_counts:
            sev_counts[sev] += 1

    crit_cell = f"**{sev_counts['critical']}**" if sev_counts["critical"] else "0"
    high_cell = f"**{sev_counts['high']}**" if sev_counts["high"] else "0"
    head_short = (report.get("head_sha") or "local")[:12]
    duration_s = f"{metrics['duration_ms'] / 1000.0:.2f} s"

    lines = [
        COMMENT_MARKER,
        "## Reporte de Seguridad — Quality Gate",
        "",
        f"**Estado:** `{status_label}` | **Commit:** `{head_short}` | **Modo:** `{mode_label}` | **Duración:** `{duration_s}`",
        "",
        f"> **Resumen:** {report['summary']}",
        "",
        "### Resumen de severidades",
        "",
        "| Crítica | Alta | Media | Baja | Escáneres (crudo) | FP filtrados | Política |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
        f"| {crit_cell} | {high_cell} | {sev_counts['medium']} | {sev_counts['low']} "
        f"| {metrics['raw_scanner_findings']} | {metrics['false_positives_filtered']} "
        "| Bloquear en `CRITICAL` / `HIGH` |",
        "",
    ]

    if validation_errors:
        lines.extend(
            [
                "> [!CAUTION]",
                "> **Validación fallida (política fail-closed activa):**",
            ]
        )
        for err in validation_errors:
            lines.append(f"> - {err}")
        lines.append("")

    if findings:
        sev_rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        ordered = sorted(findings, key=lambda item: sev_rank.get(item["severity"], 9))
        lines.extend(
            [
                f"### Hallazgos ({len(ordered)})",
                "",
                "| # | Severidad | Categoría | Ubicación | Referencia | Confianza |",
                "| :---: | :--- | :--- | :--- | :--- | :---: |",
            ]
        )
        for idx, f in enumerate(ordered, start=1):
            sev_up = f["severity"].upper()
            sev_fmt = f"**{sev_up}**" if sev_up in ("CRITICAL", "HIGH") else sev_up
            loc = _escape_table_cell(_extract_location(f["evidence"]))
            ref = _escape_table_cell(f.get("owasp_reference") or f.get("title") or "-")
            lines.append(
                f"| {idx} | {sev_fmt} | `{f['category']}` | `{loc}` | `{ref}` | `{f['confidence']:.2f}` |"
            )
        lines.append("")

        for idx, f in enumerate(ordered, start=1):
            sev_up = f["severity"].upper()
            title = f.get("title") or f"{f['category'].upper()} ({sev_up})"
            loc = _extract_location(f["evidence"])
            owasp_ref = f.get("owasp_reference") or "-"
            open_attr = " open" if sev_up in ("CRITICAL", "HIGH") else ""
            lines.extend(
                [
                    f"<details{open_attr}>",
                    f"<summary><strong>[{idx}] {sev_up} — {title} (<code>{loc}</code>)</strong></summary>",
                    "",
                    f"- **Categoría:** `{f['category']}` | **Referencia:** `{owasp_ref}` "
                    f"| **Confianza:** `{f['confidence']:.2f}` | **Aprobación manual:** `requerida`",
                    "- **Evidencia:**",
                ]
            )
            for ev in f["evidence"]:
                lines.append(f"  - `{ev}`")
            lines.extend(
                [
                    "- **Corrección sugerida:**",
                    "",
                    f["suggested_fix"],
                    "",
                    "</details>",
                    "",
                ]
            )
    else:
        lines.extend(
            [
                "### Hallazgos (0)",
                "",
                "No se detectaron vulnerabilidades OWASP, secretos expuestos ni dependencias vulnerables en el alcance analizado.",
                "",
            ]
        )

    fps = report.get("false_positives_filtered") or []
    if fps:
        lines.extend(
            [
                "<details>",
                f"<summary>Falsos positivos filtrados ({len(fps)})</summary>",
                "",
                "| Escáner | Regla | Ubicación | Motivo |",
                "| :--- | :--- | :--- | :--- |",
            ]
        )
        for fp in fps:
            scanner = _escape_table_cell(fp.get("scanner", "-"))
            rule = _escape_table_cell(fp.get("rule_id") or "-")
            loc = _escape_table_cell(fp.get("location") or "-")
            reason = _escape_table_cell(fp.get("reason", ""))
            lines.append(f"| `{scanner}` | `{rule}` | `{loc}` | {reason} |")
        lines.extend(["", "</details>", ""])

    lines.extend(
        [
            "---",
            "<sub>Revisión automatizada (`Semgrep`, `Gitleaks`, `pip-audit` y agentes IA con RAG OWASP). "
            "El merge requiere Quality Gate aprobado y revisión manual explícita.</sub>",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluador del Quality Gate DevSecOps")
    parser.add_argument("--semgrep-json", type=Path, required=True)
    parser.add_argument("--gitleaks-json", type=Path, required=True)
    parser.add_argument("--pip-audit-json", type=Path, required=True)
    parser.add_argument("--diff-file", type=Path, required=True)
    parser.add_argument("--changed-files", type=Path, required=True)
    parser.add_argument("--requirements-file", type=Path, default=Path("requirements.txt"))
    parser.add_argument("--out-report", type=Path, required=True)
    parser.add_argument("--out-comment", type=Path, required=True)
    parser.add_argument("--out-payload", type=Path, default=None)
    args = parser.parse_args()

    started = time.monotonic()

    semgrep_norm = normalize_semgrep(load_json_file(args.semgrep_json, {}))
    gitleaks_norm = normalize_gitleaks(load_json_file(args.gitleaks_json, []))
    pip_audit_norm = normalize_pip_audit(load_json_file(args.pip_audit_json, {}))

    diff_text = (
        args.diff_file.read_text(encoding="utf-8", errors="replace")
        if args.diff_file.exists()
        else ""
    )
    diff_truncated = len(diff_text) > MAX_DIFF_CHARS
    if diff_truncated:
        diff_text = diff_text[:MAX_DIFF_CHARS] + "\n... [DIFF TRUNCADO POR LÍMITE DE SEGURIDAD] ..."

    changed_files = (
        [
            line.strip()
            for line in args.changed_files.read_text(encoding="utf-8", errors="replace").splitlines()
            if line.strip()
        ]
        if args.changed_files.exists()
        else []
    )
    requirements_text = (
        args.requirements_file.read_text(encoding="utf-8", errors="replace")
        if args.requirements_file.exists()
        else ""
    )

    pr_number_raw = os.getenv("PR_NUMBER", "0").strip()
    pr_number = int(pr_number_raw) if pr_number_raw.isdigit() else 0

    repo_full = os.getenv("GITHUB_REPOSITORY", "local/vulnstore")
    repo_parts = repo_full.split("/", 1)
    repo_owner = repo_parts[0] if len(repo_parts) == 2 else ""
    repo_name = repo_parts[1] if len(repo_parts) == 2 else repo_full

    payload = {
        "pr": {
            "repo": repo_full,
            "owner": repo_owner,
            "repo_name": repo_name,
            "number": pr_number,
            "title": os.getenv("PR_TITLE", "")[:300],
            "body": os.getenv("PR_BODY", "")[:2000],
            "branch": os.getenv("PR_HEAD_REF", ""),
            "base_sha": os.getenv("PR_BASE_SHA", ""),
            "head_sha": os.getenv("PR_HEAD_SHA", ""),
            "changed_files": changed_files,
            "diff_truncated": diff_truncated,
            "diff": diff_text,
            "requirements_txt": requirements_text,
        },
        "scanners": {
            "semgrep": semgrep_norm,
            "gitleaks": gitleaks_norm,
            "pip_audit": pip_audit_norm,
        },
    }

    if args.out_payload:
        args.out_payload.parent.mkdir(parents=True, exist_ok=True)
        args.out_payload.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    webhook_url = os.getenv("N8N_WEBHOOK_URL", "").strip()
    webhook_secret = os.getenv("N8N_WEBHOOK_SECRET", "").strip()
    timeout_s = int(os.getenv("N8N_TIMEOUT_SECONDS", "180") or "180")

    validation_errors: list[str] = []
    mode_label = "n8n-multiagent-rag"

    if webhook_url:
        try:
            report = call_n8n_webhook(webhook_url, webhook_secret, payload, timeout_s)
            is_valid, validation_errors = validate_report_schema(report)
            if not is_valid:
                elapsed_ms = int((time.monotonic() - started) * 1000)
                mode_label = "n8n-schema-error-fail-closed"
                report = build_deterministic_report(
                    payload,
                    reason=(
                        "La respuesta de n8n no cumplió el esquema JSON obligatorio. "
                        "Se activó el bloqueo preventivo (fail-closed) junto con los hallazgos deterministas."
                    ),
                    fail_closed_error=True,
                    duration_ms=elapsed_ms,
                )
        except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
            elapsed_ms = int((time.monotonic() - started) * 1000)
            mode_label = "n8n-unreachable-fail-closed"
            validation_errors = [f"Error comunicando con n8n: {exc}"]
            report = build_deterministic_report(
                payload,
                reason=(
                    "No se pudo completar la revisión de agentes en n8n. "
                    "Se aplicó bloqueo preventivo (fail-closed) y se muestran los resultados de los escáneres."
                ),
                fail_closed_error=True,
                duration_ms=elapsed_ms,
            )
    else:
        elapsed_ms = int((time.monotonic() - started) * 1000)
        mode_label = "deterministic-only (N8N_WEBHOOK_URL no configurado)"
        report = build_deterministic_report(
            payload,
            reason=(
                "Revisión ejecutada únicamente con escáneres deterministas (Semgrep, Gitleaks y pip-audit) "
                "porque el secreto `N8N_WEBHOOK_URL` aún no está configurado en GitHub Actions."
            ),
            fail_closed_error=False,
            duration_ms=elapsed_ms,
        )

    # Regla determinista final: separar decisión de ejecución (el código impone el bloqueo).
    crit_high = sum(1 for f in report["findings"] if f["severity"] in ("critical", "high"))
    report["metrics"]["critical_high_findings"] = crit_high
    report["metrics"]["confirmed_findings"] = len(report["findings"])
    report["metrics"].setdefault("estimated_cost_usd", 0.0)
    report["requires_manual_approval"] = True
    if crit_high > 0:
        report["gate_decision"] = "BLOCK"

    # Renderizado unificado desde el template empresarial (sin emojis, estructurado)
    comment_md = render_pr_comment(report, mode_label, validation_errors)
    if COMMENT_MARKER not in comment_md:
        comment_md = f"{COMMENT_MARKER}\n{comment_md}"

    args.out_report.parent.mkdir(parents=True, exist_ok=True)
    args.out_report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    args.out_comment.parent.mkdir(parents=True, exist_ok=True)
    args.out_comment.write_text(comment_md, encoding="utf-8")

    print(f"Quality Gate Decision: {report['gate_decision']}")
    print(
        f"Findings: {len(report['findings'])} "
        f"(critical/high: {crit_high}, FP filtered: {report['metrics']['false_positives_filtered']})"
    )

    return 1 if report["gate_decision"] == "BLOCK" else 0


if __name__ == "__main__":
    sys.exit(main())
