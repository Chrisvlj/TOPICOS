"""Pruebas unitarias para el validador y Quality Gate (devsecops/scripts/evaluate_gate.py)."""

import importlib.util
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "devsecops" / "scripts" / "evaluate_gate.py"
SPEC = importlib.util.spec_from_file_location("evaluate_gate", MODULE_PATH)
evaluate_gate = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(evaluate_gate)


def test_validate_report_schema_accepts_valid_payload():
    report = {
        "schema_version": "1.0",
        "gate_decision": "BLOCK",
        "requires_manual_approval": True,
        "summary": "Se detectó SQL Injection en búsqueda.",
        "findings": [
            {
                "severity": "critical",
                "category": "owasp",
                "confidence": 0.96,
                "evidence": ["app/routes/store.py:13", "semgrep: raw-sql"],
                "suggested_fix": "Usar Product.query.filter(Product.name.ilike(...)).",
                "requires_approval": True,
            }
        ],
        "false_positives_filtered": [],
        "metrics": {
            "raw_scanner_findings": 1,
            "confirmed_findings": 1,
            "critical_high_findings": 1,
            "false_positives_filtered": 0,
            "duration_ms": 1450,
        },
    }
    ok, errors = evaluate_gate.validate_report_schema(report)
    assert ok is True
    assert errors == []


def test_validate_report_schema_rejects_invalid_severity_and_approval():
    bad_report = {
        "schema_version": "1.0",
        "gate_decision": "PASS_WITH_MANUAL_APPROVAL",
        "requires_manual_approval": False,
        "summary": "Resumen",
        "findings": [
            {
                "severity": "urgent",
                "category": "owasp",
                "confidence": 1.5,
                "evidence": [],
                "suggested_fix": "",
                "requires_approval": False,
            }
        ],
        "false_positives_filtered": [],
        "metrics": {
            "raw_scanner_findings": 1,
            "confirmed_findings": 1,
            "critical_high_findings": 0,
            "false_positives_filtered": 0,
            "duration_ms": 100,
        },
    }
    ok, errors = evaluate_gate.validate_report_schema(bad_report)
    assert ok is False
    assert len(errors) >= 5


def test_normalize_gitleaks_redacts_secret_value():
    items = evaluate_gate.normalize_gitleaks(
        [
            {
                "RuleID": "github-pat",
                "File": "app/routes/auth.py",
                "StartLine": 9,
                "Secret": "ghp_1234567890abcdefghijklmnop",
            }
        ]
    )
    assert len(items) == 1
    assert "1234567890" not in items[0]["match_redacted"]
    assert items[0]["match_redacted"].startswith("ghp_")


def test_deterministic_report_blocks_on_secret_or_cve_and_passes_clean_pr():
    base_payload = {
        "pr": {
            "repo": "Chrisvlj/TOPICOS",
            "number": 1,
            "base_sha": "aaa",
            "head_sha": "bbb",
        },
        "scanners": {"semgrep": [], "gitleaks": [], "pip_audit": []},
    }
    clean = evaluate_gate.build_deterministic_report(base_payload, "Sin hallazgos", False, 120)
    assert clean["gate_decision"] == "PASS_WITH_MANUAL_APPROVAL"
    assert clean["requires_manual_approval"] is True

    vuln_payload = {
        "pr": base_payload["pr"],
        "scanners": {
            "semgrep": [],
            "gitleaks": [
                {
                    "rule_id": "generic-api-key",
                    "file": "app/config.py",
                    "start_line": 4,
                    "match_redacted": "sk_t****99",
                }
            ],
            "pip_audit": [],
        },
    }
    blocked = evaluate_gate.build_deterministic_report(vuln_payload, "Secreto hallado", False, 150)
    assert blocked["gate_decision"] == "BLOCK"
    assert blocked["metrics"]["critical_high_findings"] == 1
    ok, errors = evaluate_gate.validate_report_schema(blocked)
    assert ok is True, errors


def test_normalize_pip_audit_deduplicates_advisories():
    raw = {
        "dependencies": [
            {
                "name": "pytest",
                "version": "8.4.2",
                "vulns": [
                    {"id": "PYSEC-2026-1845", "aliases": ["CVE-2025-71176"], "fix_versions": ["9.0.3"]},
                    {"id": "PYSEC-2026-1845", "aliases": ["CVE-2025-71176"], "fix_versions": ["9.0.3"]},
                ],
            }
        ]
    }
    items = evaluate_gate.normalize_pip_audit(raw)
    assert len(items) == 1
    assert items[0]["vuln_id"] == "PYSEC-2026-1845"


def test_render_pr_comment_enterprise_format_without_emojis():
    report = {
        "schema_version": "1.0",
        "head_sha": "db5f14d96bb50000",
        "gate_decision": "BLOCK",
        "requires_manual_approval": True,
        "summary": "Se detectó inyección SQL en búsqueda de productos.",
        "findings": [
            {
                "title": "SQL Injection en búsqueda de productos",
                "owasp_reference": "OWASP A03:2021 - Injection",
                "severity": "critical",
                "category": "owasp",
                "confidence": 0.95,
                "evidence": ["app/routes/store.py:14-15", "semgrep: tainted-sql-string"],
                "suggested_fix": "Usar Product.query.filter(Product.name.ilike(...)).",
                "requires_approval": True,
            }
        ],
        "false_positives_filtered": [],
        "metrics": {
            "raw_scanner_findings": 2,
            "confirmed_findings": 1,
            "critical_high_findings": 1,
            "false_positives_filtered": 0,
            "duration_ms": 18200,
        },
    }
    md = evaluate_gate.render_pr_comment(report, "n8n-multiagent-rag", [])
    assert "## Reporte de Seguridad — Quality Gate" in md
    assert "`BLOQUEADO`" in md
    assert "### Resumen de severidades" in md
    assert "<details open>" in md
    assert "Falsos positivos filtrados" not in md
    for forbidden in ("🛡️", "🚫", "⚠️", "🔴", "🟠", "🟡", "🔵"):
        assert forbidden not in md


def test_estimated_cost_usd_validation_and_schema_contract():
    import json

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "devsecops"
        / "schemas"
        / "review_output.schema.json"
    )
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    metrics_schema = schema["properties"]["metrics"]
    assert "estimated_cost_usd" in metrics_schema["properties"]
    assert metrics_schema["properties"]["estimated_cost_usd"] == {
        "type": "number",
        "minimum": 0,
    }
    assert "estimated_cost_usd" not in metrics_schema["required"]

    base_payload = {
        "pr": {"repo": "Chrisvlj/TOPICOS", "number": 14, "base_sha": "aaa", "head_sha": "bbb"},
        "scanners": {"semgrep": [], "gitleaks": [], "pip_audit": []},
    }
    det = evaluate_gate.build_deterministic_report(base_payload, "Sin hallazgos", False, 90)
    assert det["metrics"]["estimated_cost_usd"] == 0.0
    ok, errors = evaluate_gate.validate_report_schema(det)
    assert ok is True, errors

    det["metrics"]["estimated_cost_usd"] = 0.0125
    ok, errors = evaluate_gate.validate_report_schema(det)
    assert ok is True, errors

    for invalid_value in (-0.01, True, False, "0.0", None, float("nan"), float("inf")):
        bad = {**det, "metrics": {**det["metrics"], "estimated_cost_usd": invalid_value}}
        ok, errors = evaluate_gate.validate_report_schema(bad)
        assert ok is False, f"Debió rechazar estimated_cost_usd={invalid_value!r}"
        assert any("estimated_cost_usd" in err for err in errors)



