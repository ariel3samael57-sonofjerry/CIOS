#!/bin/bash
# cios_detect (logging) + cios_conduct (never_ban + conduct_ban + feed_drop). Arg: contabo|kamatera|ec2
set -e
HOSTP=$1
mkdir -p /root/cios/security/detect/backups /root/cios/security/detect/state /etc/cios-govban/backups 2>/dev/null || true
nft list ruleset > /root/cios/security/detect/backups/nft-pre-detect-$(date +%Y%m%d%H%M%S).nft 2>/dev/null || nft list ruleset > /tmp/nft-pre-detect.nft
case $HOSTP in
  contabo) ALLOWED_TCP=""; ALLOWED_UDP="51820";;
  kamatera) ALLOWED_TCP="32749"; ALLOWED_UDP="51820,23000,23001,5353";;
  ec2) ALLOWED_TCP="22"; ALLOWED_UDP="51820";;
esac
nft -f - <<EOF
table inet cios_conduct {
  set never_ban { type ipv4_addr; flags interval; }
  set conduct_ban { type ipv4_addr; flags timeout; }
  set feed_drop { type ipv4_addr; flags interval; }
  chain input {
    type filter hook input priority -15; policy accept;
  }
}
flush chain inet cios_conduct input
table inet cios_conduct {
  chain input {
    iifname "lo" accept
    ip saddr 127.0.0.0/8 accept
    ip6 saddr ::1 accept
    ip saddr @never_ban accept
    iifname "wg0" accept
    ip saddr @conduct_ban counter log prefix "CONDUCT-BAN " limit rate over 5/minute burst 10 packets drop
    ip saddr @feed_drop counter log prefix "FEED-DROP " limit rate over 5/minute burst 10 packets drop
  }
}
table inet cios_detect {
  chain input {
    type filter hook input priority -5; policy accept;
  }
}
flush chain inet cios_detect input
table inet cios_detect {
  chain input {
    ip saddr 10.8.0.0/24 accept
    ip saddr { 87.81.0.0/16, 104.29.192.0/20 } accept
    ct state new tcp flags syn counter log prefix "DETECT-SYN " limit rate over 30/minute burst 60 packets
    ct state new meta l4proto udp counter log prefix "DETECT-UDP " limit rate over 30/minute burst 60 packets
  }
}
EOF
python3 /root/cios/security/detect/conduct-state.py restore || true
echo "detect tables applied ($HOSTP)"
