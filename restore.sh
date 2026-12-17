#!/bin/bash

set -euo pipefail

BACKUP_DIR="/var/backups/servicedesk"

if [ "$#" -ne 1 ]; then
    echo "Uso: $0 fichero.sql.gz"
    exit 1
fi

BACKUP_FILE="$BACKUP_DIR/$(basename "$1")"

# Comprobar que la copia existe
if [ ! -f "$BACKUP_FILE" ]; then
    echo "Error: no existe la copia de seguridad."
    exit 1
fi

# Verificar la integridad de la copia
gzip -t "$BACKUP_FILE"

echo "Inicio de la restauración: $(date '+%Y-%m-%d %H:%M:%S')"

# Restaurar la base de datos
gzip -dc "$BACKUP_FILE" | mariadb

echo "Restauración completada: $(date '+%Y-%m-%d %H:%M:%S')"