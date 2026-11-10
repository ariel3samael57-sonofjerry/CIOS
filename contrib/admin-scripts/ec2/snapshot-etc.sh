#!/bin/bash
# snapshot-etc.sh
BACKUP_PATH="/var/backups/etc-$(date +%F-%H%M).tar.gz"
tar -czf "$BACKUP_PATH" /etc
echo "Configuration snapshot saved to: $BACKUP_PATH"
