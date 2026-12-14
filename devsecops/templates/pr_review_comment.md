<!-- vulnstore-devsecops-review -->
## Reporte de Seguridad — Quality Gate

**Estado:** `BLOQUEADO` | **Commit:** `<head_sha_12>` | **Modo:** `n8n-multiagent-rag` | **Duración:** `<segundos> s`

> **Resumen:** `<resumen ejecutivo puntual del análisis>`

### Resumen de severidades

| Crítica | Alta | Media | Baja | Escáneres (crudo) | FP filtrados | Política |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | 0 | 0 | 0 | 2 | 0 | Bloquear en `CRITICAL` / `HIGH` |

### Hallazgos (1)

| # | Severidad | Categoría | Ubicación | Referencia | Confianza |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 1 | **CRITICAL** | `owasp` | `app/routes/store.py:14-15` | `OWASP A03:2021 - Injection` | `0.95` |

<details open>
<summary><strong>[1] CRITICAL — SQL Injection en búsqueda de productos (<code>app/routes/store.py:14-15</code>)</strong></summary>

- **Categoría:** `owasp` | **Referencia:** `OWASP A03:2021 - Injection` | **Confianza:** `0.95` | **Aprobación manual:** `requerida`
- **Evidencia:**
  - `app/routes/store.py:14-15`
  - `semgrep: python.flask.security.injection.tainted-sql-string`
- **Corrección sugerida:**

```python
query = Product.query.filter_by(active=True)
if term:
    query = query.filter(Product.name.ilike(f"%{term}%"))
```

</details>

<details>
<summary>Falsos positivos filtrados (1)</summary>

| Escáner | Regla | Ubicación | Motivo |
| :--- | :--- | :--- | :--- |
| `semgrep` | `regla-ejemplo` | `archivo.py:10` | Justificación técnica verificada en el código. |

</details>

---
<sub>Revisión automatizada (`Semgrep`, `Gitleaks`, `pip-audit` y agentes IA con RAG OWASP). El merge requiere Quality Gate aprobado y revisión manual explícita.</sub>
