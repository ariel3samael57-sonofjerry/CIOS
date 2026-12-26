#!/bin/bash
# Apply new gov-ip-banlist.txt.new on a govban host with snapshot + auto-revert + verification.
# Env: SEC (sec dir), GENARGS (generator args), STATE_IP (probation/state probe IP),
#      MIL_IP, TOR_IP, VPN_IP, NOPHONE (optional --no-phone for probe)
set -u
SEC=${SEC:?}; GENARGS=${GENARGS:?}; STATE_IP=${STATE_IP:?}
MIL_IP=${MIL_IP:-55.1.2.3}; TOR_IP=${TOR_IP:?}; VPN_IP=${VPN_IP:?}; NOPHONE=${NOPHONE:-}
TS=$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$SEC/backups"
echo "== snapshot $TS =="
nft list ruleset > "$SEC/backups/ruleset-pre-localgov-$TS.nft"
cp "$SEC/gov-ip-banlist.txt" "$SEC/backups/gov-ip-banlist-pre-localgov-$TS.txt"
cp "$SEC/cios-govban.nft" "$SEC/backups/cios-govban-pre-localgov-$TS.nft" 2>/dev/null || true
echo "== arm auto-revert 420s =="
systemd-run --unit=govban-autorevert-localgov --on-active=420 "$SEC/govban-restore.sh" "$SEC/backups/ruleset-pre-localgov-$TS.nft" || true
echo "== install banlist + generate =="
cp "$SEC/gov-ip-banlist.txt.new" "$SEC/gov-ip-banlist.txt"
python3 "$SEC/gen-govban-nft.py" $GENARGS --out "$SEC/cios-govban.nft.new" > "$SEC/backups/gen-localgov-$TS.json" 2>&1
cat "$SEC/backups/gen-localgov-$TS.json"
echo "== apply (delete-table-then-load) =="
{ echo "delete table inet cios_govban"; cat "$SEC/cios-govban.nft.new"; } > "$SEC/cios-govban-apply.nft"
nft -c -f "$SEC/cios-govban-apply.nft" && nft -f "$SEC/cios-govban-apply.nft" && echo APPLY_OK
cp "$SEC/cios-govban.nft.new" "$SEC/cios-govban.nft"
echo "== sets =="
python3 - <<'PYEOF'
import subprocess, json
out = subprocess.run(["nft","-j","list","table","inet","cios_govban"],capture_output=True,text=True).stdout
try:
    data = json.loads(out)
    for item in data.get("nftables",[]):
        s = item.get("set")
        if s:
            print(s["name"], len(s.get("elem",[])))
except Exception as e:
    print("set count parse fail", e)
PYEOF
echo "== wg handshakes =="
wg show wg0 latest-handshakes 2>/dev/null || true
echo "== deps =="
for u in https://github.com https://huggingface.co https://api.telegram.org https://api-fxtrade.oanda.com; do
  printf "%s -> " "$u"; curl -s -o /dev/null -w "%{http_code}\n" --max-time 10 "$u" || echo FAIL
done
getent hosts github.com >/dev/null && echo "DNS OK" || echo "DNS FAIL"
echo "== probe =="
python3 "$SEC/govban-probe.py" --mil-ip "$MIL_IP" --state-ip "$STATE_IP" --tor-ip "$TOR_IP" --vpn-ip "$VPN_IP" $NOPHONE
echo "== persistence restart =="
systemctl restart cios-govban.service && nft list table inet cios_govban >/dev/null && echo PERSIST_OK
echo "== cancel auto-revert =="
systemctl stop govban-autorevert-localgov.timer 2>/dev/null; systemctl stop govban-autorevert-localgov.service 2>/dev/null; echo cancelled
systemctl start cios-govban-telemetry.service 2>/dev/null || true
echo "APPLY_HOST_DONE $TS"
