#!/bin/sh
# Revert Contabo phone path to pre-phone state (snapshots in /root/cios/security/backups/*pre-phone*).
set -e
for k in $(wg show wg0 peers); do
  case "$k" in
    hycsCZ7DtzAo6pNDQj9pS/Q+B9mcaOfCNS1qlGczEW8=|FXSMk7KW6yHw7xDulji2UiqqAU8YFaPKQFmbd4KyDlc=) ;;
    *) wg set wg0 peer "$k" remove ;;
  esac
done
cp /root/cios/security/backups/wg0.conf-pre-phone-20261211T2104Z /etc/wireguard/wg0.conf
ip addr del fd08::1/64 dev wg0 2>/dev/null || true
cp /root/cios/security/backups/cios-govban-pre-phone-20261211T2104Z.nft /root/cios/security/cios-govban.nft
systemctl restart cios-govban.service
rm -f /etc/sysctl.d/99-cios-phone-forward.conf /etc/systemd/resolved.conf.d/cios-phone.conf /etc/dnsmasq.d/cios-phone.conf; systemctl disable --now dnsmasq 2>/dev/null || true
sysctl -w net.ipv4.ip_forward=0 net.ipv6.conf.all.forwarding=0
systemctl restart systemd-resolved
ufw delete allow from 10.8.0.10 to 10.8.0.1 port 53 proto udp 2>/dev/null || true
ufw delete allow from 10.8.0.10 to 10.8.0.1 port 53 proto tcp 2>/dev/null || true
ufw delete allow from fd08::10 to fd08::1 port 53 proto udp 2>/dev/null || true
ufw delete allow from fd08::10 to fd08::1 port 53 proto tcp 2>/dev/null || true
ufw route delete allow in on wg0 out on eth0 from 10.8.0.10 to any 2>/dev/null || true
ufw route delete allow in on wg0 out on eth0 from fd08::10 to any 2>/dev/null || true
echo "phone path rolled back"
