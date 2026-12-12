#!/bin/sh
set -e
backup="$1"
[ -f "$backup" ] || exit 1
nft -c -f "$backup" >/dev/null 2>&1 || {
  sed '/meta l4proto ipv6-icmp xt match icmp6/d' "$backup" >"$backup".clean
  nft -c -f "$backup".clean
  nft -f "$backup".clean
  rm -f "$backup".clean
  exit 0
}
nft -f "$backup"
systemctl reset-failed govban-restore.service || true
