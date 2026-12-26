#!/bin/sh
# Add Adam phone WireGuard peer (Contabo). Usage: add-phone-peer.sh <phone-public-key>
# Live-adds peer without restarting wg0, persists Peer block to wg0.conf, proves mesh peers unaffected.
set -e
KEY="$1"
echo "$KEY" | grep -Eq "^[A-Za-z0-9+/]{43}=$" || { echo "invalid WireGuard public key format"; exit 1; }
wg set wg0 peer "$KEY" allowed-ips 10.8.0.10/32,fd08::10/128
if ! grep -q "$KEY" /etc/wireguard/wg0.conf; then
  printf "\n[Peer]\n# Adam phone S200 X (added %s)\nPublicKey = %s\nAllowedIPs = 10.8.0.10/32, fd08::10/128\n" "$(date -u +%FT%TZ)" "$KEY" >> /etc/wireguard/wg0.conf
fi
echo "peer added + persisted; handshakes:"
wg show wg0 latest-handshakes
wg show wg0 peers
