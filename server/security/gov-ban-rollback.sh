#!/bin/sh
# Roll back CIOS gov-ban: remove live table and disable persistence. Snapshot pre-ban ruleset in /root/cios/security/backups/
set -e
nft delete table inet cios_govban 2>/dev/null || true
systemctl disable --now cios-govban.service 2>/dev/null || true
echo "gov-ban rolled back"
