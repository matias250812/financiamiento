#!/bin/sh
# Respaldo diario de convocatorias.db con sqlite3 ".backup"
# (copia consistente aunque la app esté escribiendo).
# Se instala en /usr/local/bin/radar-backup.sh
set -eu

DB=/opt/radar/app/convocatorias.db
DESTINO=/var/backups/radar
DIAS=30

ARCHIVO="$DESTINO/convocatorias-$(date +%F).db"

sqlite3 "$DB" ".backup '$ARCHIVO'"

# Verificar que la copia sea válida
if [ "$(sqlite3 "$ARCHIVO" 'PRAGMA integrity_check;')" != "ok" ]; then
    echo "ERROR: el respaldo $ARCHIVO no pasó integrity_check" >&2
    exit 1
fi

# Borrar respaldos de más de $DIAS días
find "$DESTINO" -name 'convocatorias-*.db' -type f -mtime +"$DIAS" -delete

echo "Respaldo OK: $ARCHIVO"
