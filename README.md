# VulnStore

Aplicación web educativa de comercio electrónico para probar un sistema de revisión de seguridad de Pull Requests.

## Estado inicial

Esta primera versión es la **base funcional** que se sube a `main`. Está construida con Flask, SQLite y SQLAlchemy. Los escenarios vulnerables se incorporarán después en ramas independientes para crear Pull Requests controlados.

> Uso exclusivamente académico. No desplegar en producción.

## Levantar con Docker

Requiere Docker con el plugin Compose v2.

```bash
cp .env.example .env   # opcional: personaliza SECRET_KEY y APP_PORT
docker compose up --build
```

Abre http://127.0.0.1:5000. La base SQLite se guarda en el volumen `vulnstore-data` y los datos de demostración se crean automáticamente al arrancar.

```bash
docker compose up -d --build          # en segundo plano
docker compose logs -f web            # ver logs
docker compose down                   # detener (conserva la base de datos)
docker compose down -v                # detener y borrar la base de datos
docker compose --profile test run --rm --build tests   # ejecutar pytest
```

Para desactivar la siembra de datos de demostración, define `SEED_DEMO=false` en `.env` antes de arrancar.

## Requisitos

- Python 3.10+
- Git
- (Opcional) GitHub CLI

## Instalación en Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
flask --app run.py init-db
flask --app run.py seed-demo
flask --app run.py run --debug
```

Abre http://127.0.0.1:5000

## Instalación en Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask --app run.py init-db
flask --app run.py seed-demo
flask --app run.py run --debug
```

## Cuentas de demostración

Después de ejecutar `seed-demo`:

- Administrador: `admin@vulnstore.local` / `AdminDemo123!`
- Cliente: `cliente@vulnstore.local` / `ClienteDemo123!`

Son credenciales ficticias para el entorno local.

## Funcionalidades

- Interfaz neo-retail responsive, con fuentes WOFF2 e ilustraciones WebP locales.
- Seis productos de demostración con galería de dos vistas sin JavaScript.
- Registro, inicio y cierre de sesión.
- Catálogo y búsqueda de productos.
- Carrito en sesión y creación de pedidos.
- Historial de pedidos del usuario autenticado.
- Comentarios de productos.
- Panel administrativo básico para crear productos y consultar pedidos.
- Protección CSRF en formularios.
- Contraseñas con hash.
- Consultas ORM parametrizadas.
- Control de acceso por rol y propiedad del pedido.

Los productos creados desde el panel administrativo usan una ilustración de
respaldo. El mapeo de imágenes es estático y no modifica el modelo `Product`.

### Recursos visuales

Los WebP de `app/static/img/products/` se generan a partir de las fuentes SVG
de `scripts/art_sources/`:

```bash
python scripts/generate_product_art.py
python scripts/build_product_webp.py
```

El segundo comando requiere Pillow y Microsoft Edge (o `EDGE_PATH`). El runtime
no necesita ninguna de las dos cosas ni realiza peticiones externas.

## Subir la base a GitHub

Crea un repositorio vacío en GitHub y ejecuta desde esta carpeta:

```bash
git init
git add .
git commit -m "chore: add VulnStore baseline"
git branch -M main
git remote add origin https://github.com/USUARIO/vulnstore.git
git push -u origin main
```

## Cómo preparar los Pull Requests de evaluación

No introduzcas todos los errores en `main`. Mantén `main` como referencia funcional y crea una rama por escenario:

1. `test/sql-injection`
2. `test/xss`
3. `test/idor`
4. `test/weak-auth`
5. `test/exposed-secret`
6. `test/vulnerable-dependency`
7. `test/csrf-regression`

Cada rama debe partir de `main`, introducir **un cambio intencional principal** y abrir un PR separado. Así puedes saber qué debía detectar el sistema y medir falsos positivos con ramas seguras.

Consulta `docs/PR_SCENARIOS.md` para el plan de escenarios. Los escenarios peligrosos deben permanecer en ramas de laboratorio y nunca combinarse en `main`.

## Comandos útiles

```bash
pytest
```
