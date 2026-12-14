## Qué cambia y por qué
<!-- Resume en 2-4 líneas el objetivo técnico o de negocio de este Pull Request. -->
- **Descripción:**
- **Issue / Ticket / Escenario de evaluación:** *(ej. `#12` o `V01` de `docs/PR_SCENARIOS.md`)*

### Tipo de cambio
<!-- Marca con [x] las opciones que apliquen -->
- [ ] Nueva funcionalidad (`feat`)
- [ ] Corrección de error (`fix`)
- [ ] Corrección o endurecimiento de seguridad (`security`)
- [ ] Refactorización / deuda técnica (`refactor`)
- [ ] Documentación / configuración (`docs` / `chore`)
- [ ] Escenario de evaluación DevSecOps *(NO hacer merge a `main` si es rama vulnerable)*

---

## Superficie de riesgo DevSecOps / OWASP
<!-- Enfoque empresarial (OWASP / Microsoft / Google): marca las áreas que toca este PR para orientar la revisión de seguridad. -->
- [ ] **Entrada/Salida de usuario (OWASP A03 — SQLi / XSS):** toca consultas a base de datos, plantillas Jinja2 o datos provenientes de `request.args` / `request.form`.
- [ ] **Autenticación y Control de Acceso (OWASP A01 / A07 — IDOR / RBAC / Auth):** modifica login, registro, sesiones, roles (`@admin_required`) o consulta de recursos por ID (`/orders/<id>`).
- [ ] **Protección CSRF y configuración (OWASP A05):** modifica formularios POST, `CSRFProtect`, cookies o configuración en `app/__init__.py`.
- [ ] **Secretos y credenciales (OWASP A02):** agrega o modifica lectura de variables de entorno o archivos `.env.example`.
- [ ] **Dependencias y cadena de suministro (OWASP A06):** agrega, elimina o cambia versiones en `requirements.txt` o `Dockerfile`.
- [ ] **CI/CD o flujos de automatización:** modifica `.github/workflows/`, `skills/` o `devsecops/`.

---

## Verificación y pruebas
- [ ] Las pruebas unitarias (`pytest`) pasan localmente o en CI.
- [ ] Revisé el resultado del **Security Quality Gate** (Semgrep, Gitleaks, `pip-audit` y agentes de IA en n8n).
- [ ] Confirmé que no se incluyeron secretos, contraseñas ni tokens reales en el diff.

**Cómo probar este cambio:**
1.
2.

---

## Control de calidad y aprobación humana
> **Principio de control:** *el agente propone, las herramientas verifican y la persona decide.*
> Ningún Pull Request puede integrarse sin pasar el **Security Quality Gate** y contar con **aprobación manual explícita**.
