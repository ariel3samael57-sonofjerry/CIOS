#!/bin/bash
# cios_spoof: martian + protect-spoof + DNS pin. Arg: contabo|kamatera|ec2
set -e
H=$1
case $H in
  contabo) RESOLVERS="195.179.224.53, 209.126.15.53"; MARTIAN172="172.16.0.0/12,"; EC2EXC="";;
  kamatera) RESOLVERS="8.8.8.8, 8.8.4.4"; MARTIAN172="172.16.0.0/12,"; EC2EXC="";;
  ec2) RESOLVERS="172.31.0.2, 9.9.9.9, 149.112.112.112"; MARTIAN172=""; EC2EXC="ip saddr { 87.81.0.0/16, 104.29.192.0/20 } tcp dport 22 accept";;
esac
nft list ruleset > /root/cios/security/detect/backups/nft-pre-spoof-$(date +%Y%m%d%H%M%S).nft 2>/dev/null || true
nft -f - <<EOF
table inet cios_spoof {
  set protect_spoof { type ipv4_addr; flags interval; elements = { 87.81.0.0/16, 104.29.192.0/20, 77.216.221.30/32, 195.88.24.195/32, 18.225.180.43/32 } }
  set resolvers { type ipv4_addr; elements = { $RESOLVERS } }
  chain input {
    type filter hook input priority -20; policy accept;
    iifname "lo" accept
    iifname "wg0" accept
    ct state established,related accept
    udp dport 51820 accept
    $EC2EXC
    ip saddr { 127.0.0.0/8, 10.0.0.0/8, $MARTIAN172 192.168.0.0/16, 169.254.0.0/16, 0.0.0.0/8 } counter log prefix "SPOOF-MARTIAN " limit rate over 10/minute burst 20 packets drop
    ip saddr 100.64.0.0/10 counter log prefix "SPOOF-CGNAT " limit rate over 10/minute burst 20 packets drop
    ip6 saddr { ::1/128, fd08::/64, fc00::/7 } counter log prefix "SPOOF-MARTIAN6 " limit rate over 10/minute burst 20 packets drop
    meta l4proto { tcp, udp } ip6 saddr fe80::/10 counter log prefix "SPOOF-LINKLOCAL " limit rate over 10/minute burst 20 packets drop
    ct state new ip saddr @protect_spoof counter log prefix "SPOOF-PROTECT " limit rate over 10/minute burst 20 packets drop
    udp sport 53 ip saddr != @resolvers counter log prefix "SPOOF-DNS " limit rate over 10/minute burst 20 packets drop
    tcp sport 53 ip saddr != @resolvers counter log prefix "SPOOF-DNS " limit rate over 10/minute burst 20 packets drop
  }
}
EOF
# sysctl hardening
cat > /etc/sysctl.d/99-cios-spoof.conf <<'SYS'
net.ipv4.conf.all.rp_filter = 1
net.ipv4.conf.default.rp_filter = 1
net.ipv4.conf.wg0.rp_filter = 2
net.ipv4.conf.all.log_martians = 1
net.ipv4.conf.default.log_martians = 1
SYS
sysctl -p /etc/sysctl.d/99-cios-spoof.conf >/dev/null 2>&1 || true
sysctl net.ipv4.conf.all.rp_filter net.ipv4.conf.wg0.rp_filter net.ipv4.conf.all.log_martians 2>/dev/null || true
echo "spoof applied ($H)"
