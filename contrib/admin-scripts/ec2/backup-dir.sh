#!/bin/bash
# backup-dir.sh
SOURCE_DIR="/var/www"
BACKUP_DIR="/var/backups"
DATE=$(date +%F)
FILENAME="backup-${DATE}.tar.gz"

mkdir -p "$BACKUP_DIR"
tar -czf "$BACKUP_DIR/$FILENAME" "$SOURCE_DIR"

# Remove backups older than 7 days
find "$BACKUP_DIR" -name "backup-*.tar.gz" -mtime +7 -delete

echo "Backup completed: $BACKUP_DIR/$FILENAME"
