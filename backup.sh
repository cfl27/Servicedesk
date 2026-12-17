#!/bin/bash

set -euo pipefail
umask 077

BACKUP_DIR="/var/backups/servicedesk"
DATABASE="servicedesk"
DATE=$(date +%Y-%m-%d_%H-%M-%S)
BACKUP_FILE="$BACKUP_DIR/${DATABASE}_${DATE}.sql.gz"

TEMP_FILE=$(mktemp "$BACKUP_DIR/.backup_XXXXXX")
trap 'rm -f "$TEMP_FILE"' EXIT

# Exportación y compresión de la base de datos
mariadb-dump --single-transaction --quick \
    --databases "$DATABASE" | gzip > "$TEMP_FILE"

# Verificación de la copia
test -s "$TEMP_FILE"
gzip -t "$TEMP_FILE"

# Almacenamiento de la copia validada
mv "$TEMP_FILE" "$BACKUP_FILE"

# Eliminación de copias con más de siete días
find "$BACKUP_DIR" -type f \
    -name "servicedesk_*.sql.gz" -mmin +10080 -delete

echo "$(date '+%Y-%m-%d %H:%M:%S') - Backup realizado correctamente: $BACKUP_FILE"