# VulnStore

VulnStore es una aplicación web de comercio electrónico desarrollada con Flask, SQLAlchemy y SQLite. El backend y el frontend se integran en un único servicio: las vistas se renderizan en el servidor mediante Jinja2 y los recursos estáticos se sirven desde la misma aplicación.

## Funcionalidades

- Catálogo de productos con búsqueda.
- Ficha de producto con galería de dos vistas.
- Registro, inicio y cierre de sesión.
- Carrito de compra y confirmación de pedidos.
- Historial y detalle de pedidos por usuario.
- Comentarios en las fichas de producto.
- Panel administrativo para crear productos, consultar inventario y revisar pedidos.
- Control de acceso por rol de usuario.
- Protección CSRF en formularios.
- Contraseñas almacenadas con hash.
- Interfaz responsive con recursos locales.

## Tecnologías

- Python 3.10 o superior.
- Flask, Flask-SQLAlchemy, Flask-Login y Flask-WTF.
- SQLite como base de datos.
- Jinja2, HTML y CSS para la interfaz.
- Gunicorn como servidor WSGI en los contenedores.

## Requisitos

Para ejecutar la aplicación se necesita una de las siguientes opciones:

- Docker con el plugin Compose v2.
- Podman con `podman compose` o `podman-compose`.
- Python 3.10 o superior para una ejecución local sin contenedores.

El puerto predeterminado es `5000`. Puede cambiarse mediante la variable `APP_PORT`.

## Variables de entorno

El archivo `.env.example` contiene los valores de referencia:

| Variable | Descripción |
| --- | --- |
| `SECRET_KEY` | Clave utilizada por Flask para firmar sesiones y formularios. |
| `DATABASE_URL` | Dirección de la base de datos SQLite. |
| `APP_PORT` | Puerto publicado por Docker Compose o Podman Compose. |
| `SEED_DEMO` | Activa o desactiva la carga inicial de datos en contenedores. |

Para crear el archivo de entorno local:

```bash
cp .env.example .env
```

En Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

## Ejecución con Docker

Iniciar la aplicación en primer plano:

```bash
docker compose up --build
```

Iniciar en segundo plano:

```bash
docker compose up --build -d
```

Consultar los logs:

```bash
docker compose logs -f web
```

Detener los contenedores conservando la base de datos:

```bash
docker compose down
```

Detener los contenedores y eliminar la base de datos:

```bash
docker compose down -v
```

La aplicación queda disponible en:

```text
http://127.0.0.1:5000
```

La base de datos se conserva en el volumen definido por Compose. Los datos iniciales se cargan automáticamente al iniciar el contenedor.

## Ejecución con Podman

En Windows y macOS, Podman requiere una máquina virtual. La primera vez:

```bash
podman machine init
podman machine start
```

Iniciar la aplicación:

```bash
podman compose up --build -d
```

Si la instalación no incluye el comando `podman compose`, utilizar `podman-compose`:

```bash
podman-compose up --build -d
```

Consultar los logs:

```bash
podman compose logs -f web
```

Detener los contenedores:

```bash
podman compose down
```

Detener los contenedores y eliminar la base de datos:

```bash
podman compose down -v
```

La aplicación queda disponible en:

```text
http://127.0.0.1:5000
```

## Ejecución local sin Docker ni Podman

### Windows

Desde PowerShell, en la raíz del proyecto:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
flask --app run.py init-db
flask --app run.py seed-demo
flask --app run.py run --debug
```

### Linux y macOS

Desde una terminal, en la raíz del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
flask --app run.py init-db
flask --app run.py seed-demo
flask --app run.py run --debug
```

La aplicación queda disponible en:

```text
http://127.0.0.1:5000
```

El comando `init-db` crea las tablas y `seed-demo` carga los productos y las cuentas de ejemplo. Ambos comandos son idempotentes. La base de datos local se almacena en `instance/vulnstore.db`.

Para detener el servidor local, utilizar `Ctrl+C`.

## Cuentas de ejemplo

Las cuentas se crean al ejecutar `seed-demo` o al iniciar los contenedores con `SEED_DEMO=true`.

| Rol | Correo | Contraseña |
| --- | --- | --- |
| Administrador | `admin@vulnstore.local` | `AdminDemo123!` |
| Cliente | `cliente@vulnstore.local` | `ClienteDemo123!` |

## Ejecución de pruebas

Las pruebas utilizan una base de datos SQLite aislada y no modifican la base de datos local.

### Docker

```bash
docker compose --profile test run --rm --build tests
```

### Podman

```bash
podman compose --profile test run --rm --build tests
```

Si se utiliza `podman-compose`:

```bash
podman-compose --profile test run --rm --build tests
```

### Ejecución local

Con el entorno virtual activado:

```bash
python -m pytest
```
