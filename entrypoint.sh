#!/bin/sh
set -eu

# Crea el esquema y siembra los datos de demostración (operación idempotente).
if [ "${SEED_DEMO:-true}" = "true" ]; then
    echo "Inicializando base de datos y datos de demostración..."
    flask --app run.py seed-demo
fi

exec "$@"
