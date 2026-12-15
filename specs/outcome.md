# Spec: Outcome (Problema, Resultado Esperado e Indicadores)

**Proyecto:** Revisión Automatizada de Seguridad en Pull Requests mediante Agentes de IA  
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

## 5. Indicadores de éxito (Línea base y mediciones reales)

| Indicador | Meta | Medición actual en laboratorio (PostgreSQL `v_pr_review_metrics`) |
| --- | --- | --- |
| **Detección frente a vulnerabilidades sembradas** | Detectar los 3 tipos (`OWASP`, `secret`, `dependency`) | V01 SQLi detectado (`CRITICAL`, `app/routes/store.py:14-15`); pendientes de ejecutar V05 (secreto) y V06 (dependencia) en Bloque 2 |
| **Reducción de ruido / falsos positivos** | 0 bloqueos en PRs seguros; consolidación sobre escáner crudo | En PR #1 baseline: `13` alertas crudas consolidadas a `6` (`1` FP explícito); con Semgrep *diff-aware*: `2` alertas exactas de SQLi. En PR #2 (`test/safe-query`): **`0` hallazgos / `0` FP** |
| **Tiempo de revisión automatizada vs. manual** | `< 2 min` por PR (vs. `15–30 min` revisión manual) | **PR #2 (seguro): `16.43 s`** en n8n (`52 s` total CI). **PR #1 (vulnerable): `27.40 s – 83.08 s`** en n8n |
| **PRs con hallazgo crítico integrados sin aprobación** | **0** (calidad preservada) | **0** — `enforce_admins: true` + `required_approving_review_count: 1` + política *fail-closed* activos en `main` |
