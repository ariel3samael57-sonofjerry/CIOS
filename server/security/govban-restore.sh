#!/bin/sh
# One-command restore of a gov-ban snapshot: govban-restore.sh <snapshot.nft>
set -e
nft delete table inet cios_govban 2>/dev/null || true
nft -f "$1"
echo "gov-ban restored from $1"
