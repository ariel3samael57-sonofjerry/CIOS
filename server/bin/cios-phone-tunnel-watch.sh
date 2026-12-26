#!/bin/bash
# Phone tunnel health watch: server-side faults + handshake transition alerts
STATE=/root/cios/state/phone-tunnel-watch.state
LOG=/root/cios/state/phone-tunnel-watch.log
PHONE_KEY="fE3JBe7Sie/2xDTQUw7DsmfUFOdfomC3zHgW+fQrY2Y="
now=$(date +%s)
hs=$(wg show wg0 latest-handshakes 2>/dev/null | grep "^$PHONE_KEY" | cut -f2)
age=$(( now - ${hs:-0} ))
faults=""
systemctl is-active --quiet wg-quick@wg0 || faults="$faults wg-down"
systemctl is-active --quiet dnsmasq || faults="$faults dnsmasq-down"
nft list chain inet cios_govban gov_forward 2>/dev/null | grep -q "maxseg size set 1240" || faults="$faults mss-clamp-missing"
nft list tables 2>/dev/null | grep -q cios_govban || faults="$faults govban-missing"
prev=$(cat "$STATE" 2>/dev/null || echo ok)
status=ok
[ -n "$faults" ] && status="fault:$faults"
if [ "$age" -gt 900 ] && [ "$prev" = "ok" ]; then status="stale-handshake:${age}s"; fi
echo "$(date -u +%FT%TZ) age=${age}s status=$status prev=$prev" >> "$LOG"
if [ "$status" != "ok" ] && [ "$status" != "$prev" ]; then
  /root/cios/bin/tg-notify "[PHONE TUNNEL] $status (handshake age ${age}s) — server-side check needed" 2>/dev/null || true
fi
if [ "$status" = "ok" ] && [ "$prev" != "ok" ]; then
  /root/cios/bin/tg-notify "[PHONE TUNNEL] recovered — handshake fresh (${age}s), all server checks pass" 2>/dev/null || true
fi
echo "$status" > "$STATE"
