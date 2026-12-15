# Spec: Outcome (Problema, Resultado Esperado e Indicadores)

**Proyecto:** Revisión Automatizada de Seguridad en Pull Requests mediante Agentes de IA  
**Estudiante:** Christian Valdespino (`8-1014-2353`)  
**Curso:** Tópicos Especiales II — U.T.P. F.I.S.C. (`1GS-241 II 2026`)  
**Docente:** Prof. Regis Rivera  
**Repositorio:** `Chrisvlj/TOPICOS` (`VulnStore`)

---

## 1. Pregunta guía y problema

**Pregunta central:** *¿Cómo utilizar IA con multiagentes para acelerar el ciclo completo de desarrollo de software sin sacrificar calidad?*

La generación asistida de código acelera la implementación, pero introduce riesgos recurrentes cuando las revisiones de seguridad son manuales, lentas o inconsistentes:

| Situación actual | Consecuencia |
| --- | --- |
| Revisión de seguridad manual o tardía | Vulnerabilidades OWASP llegan a la rama `main` |
| Claves y tokens hardcodeados accidentalmente | Exposición de credenciales en el historial Git |
| Dependencias sin auditoría continua | Uso de librerías con CVE públicas explotables |
| Hallazgos crudos difíciles de interpretar | Retraso en remediación y fatiga por falsos positivos |

## 2. Usuario objetivo

Desarrollador individual o equipo pequeño que integra código mediante **Pull Requests en GitHub** con apoyo de herramientas de IA y necesita un control automático, explicable y bloqueante antes del `merge`.

## 3. Resultado esperado (Outcome)

Que **cada Pull Request hacia `main`** ejecute de forma automática una revisión de seguridad que:
1. **Detecte** vulnerabilidades OWASP (SQLi, XSS, IDOR, autenticación débil, CSRF), secretos expuestos y dependencias inseguras.
2. **Filtre** falsos positivos combinando escáneres deterministas sin IA con agentes especializados apoyados en guías OWASP (RAG).
3. **Explique** cada hallazgo en lenguaje claro, con evidencia (`archivo:línea` + regla del escáner) y proponga una corrección concreta en formato JSON validado.
4. **Bloquee** el `merge` mediante un *Quality Gate* y *Branch Protection* hasta que los hallazgos críticos/altos se corrijan y una persona apruebe manualmente.
5. **Registre** cada ejecución en base de datos para trazabilidad y medición de métricas.

## 4. Alcance

| Incluye | No incluye |
| --- | --- |
| Repositorio de laboratorio en Python/Flask (`VulnStore`) | Pruebas de intrusión dinámicas (DAST / pentesting) |
| Tres categorías: OWASP, secretos y dependencias (`pip-audit`) | Despliegue a producción |
| Comentario estructurado con remediación propuesta en el PR | Autocorrección o merge automático sin aprobación humana |
| Quality Gate en GitHub Actions + Branch Protection en `main` | Revisión simultánea de múltiples lenguajes/repositorios |
| Auditoría persistente en PostgreSQL (`pr_review_runs`) | |

## 5. Indicadores de éxito (Resultados medidos en laboratorio — PostgreSQL `v_pr_review_metrics`)

| Indicador | Meta | Resultado medido (5 PRs evaluados en vivo) |
| --- | --- | --- |
| **Detección frente a vulnerabilidades sembradas** | Detectar los 3 tipos (`OWASP`, `secret`, `dependency`) | **4/4 escenarios vulnerables detectados y bloqueados (100 %):** V01 SQLi (PR #1), V05 Secretos (PR #11), V06 Dependencias CVE (PR #12) y V03 IDOR semántico donde Semgrep dio `0` (PR #13) |
| **Falsos positivos / aporte de la IA sobre el escáner solo** | `0` bloqueos en PR seguro; aporte semántico comprobado | **PR #2 (`test/safe-query`):** `0` hallazgos y `0` FP (`PASS`). **PR #13 (`test/idor`):** Semgrep `0` → Agente OWASP detecta IDOR (`HIGH`). **PR #11 (`test/exposed-secret`):** Gitleaks `1` → Agente detecta 2ª credencial custom. **PR #1 baseline:** `13` alertas crudas consolidadas a `6` (`1` FP filtrado) |
| **Tiempo de revisión automatizada vs. manual** | `< 2 min` por PR (vs. `15–30 min` manual) | **Promedio: `38.2 s` en n8n** (`16.43 s` en PR seguro #2; `26.48 s`–`57.77 s` en PRs vulnerables #1, #11, #12, #13) |
| **PRs con hallazgo crítico integrados sin aprobación** | **0** (calidad preservada) | **0** — `enforce_admins: true`, `required_approving_review_count: 1` y política *fail-closed* activos en `main` |

### Resumen por Pull Request evaluado

| PR | Rama / Escenario | Escáneres (crudo) | Hallazgos IA | Críticos/Altos | Decisión | `schema_valid` | Duración n8n |
| :---: | :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| **#1** | `test/sql-injection` (V01) | 2 | 1 | 1 (`CRITICAL`) | `BLOCK` | `true` | `39.96 s` |
| **#2** | `test/safe-query` (Negativo) | 0 | 0 | 0 | `PASS_WITH_MANUAL_APPROVAL` | `true` | `16.43 s` |
| **#11** | `test/exposed-secret` (V05) | 1 | 3 | 3 (`2C / 1H`) | `BLOCK` | `true` | `50.26 s` |
| **#12** | `test/vulnerable-dependency` (V06) | 3 | 4 | 3 (`3H / 1M`) | `BLOCK` | `true` | `57.77 s` |
| **#13** | `test/idor` (V03) | 0 | 1 | 1 (`HIGH`) | `BLOCK` | `true` | `26.48 s` |
