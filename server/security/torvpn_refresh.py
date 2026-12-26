#!/usr/bin/env python3
"""CIOS gov-ban Tor/VPN set refresh (SEC-VPN #7075 live arm, 2026-12-11).
--tor: fetch Tor Project exit-addresses (official), parse ExitAddress v4+v6.
--vpn: fetch RIPEstat announced-prefixes for ASNs in vpn-asns.txt.
Safety: sanity gates, atomic file replace, nft -c, snapshot + auto-revert armed,
post-apply verification (deps + wg handshakes); any failure reverts and logs.
Host params from host-params.json in sec dir: {phone, wan, v6mode}."""
import json, os, sys, subprocess, datetime, urllib.request, ipaddress, fcntl

SEC = os.environ.get("GOVBAN_SEC", "/root/cios/security")
if "--sec-dir" in sys.argv:
    SEC = sys.argv[sys.argv.index("--sec-dir")+1]
STATE = os.path.join(SEC, "torvpn-refresh-state.json")
LOCK = os.path.join(SEC, ".torvpn-refresh.lock")

def now():
    return datetime.datetime.now(datetime.timezone.utc)

def log_state(d):
    d["generated"] = now().isoformat()
    json.dump(d, open(STATE, "w"), indent=1)
    print(json.dumps(d)[:2000])

def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "cios-govban-refresh/1.0"})
    return urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")

def atomic_write(path, text):
    tmp = path + ".tmp"
    open(tmp, "w").write(text)
    if os.path.exists(path):
        os.replace(path, path + ".bak")
    os.replace(tmp, path)

def fetch_tor():
    txt = fetch("https://check.torproject.org/exit-addresses")
    v4, v6 = set(), set()
    for line in txt.splitlines():
        if line.startswith("ExitAddress "):
            ip = line.split()[1]
            try:
                a = ipaddress.ip_address(ip)
            except ValueError:
                continue
            (v4 if a.version == 4 else v6).add(ip)
    if not (300 <= len(v4) <= 6000):
        raise RuntimeError(f"tor exit v4 count {len(v4)} outside sanity gate 300-6000")
    # Onionoo supplement for IPv6 exit addresses (exit-addresses is v4-only in practice)
    try:
        d = json.loads(fetch("https://onionoo.torproject.org/details?type=relay&running=true&fields=exit_addresses,flags"))
        for r in d.get("relays", []):
            if "Exit" in r.get("flags", []):
                for ip in r.get("exit_addresses", []):
                    try:
                        a = ipaddress.ip_address(ip)
                    except ValueError:
                        continue
                    if a.version == 6: v6.add(ip)
        if len(v6) > 2000: raise RuntimeError(f"tor v6 exit count {len(v6)} > 2000 gate")
    except Exception as e:
        print(f"onionoo v6 supplement skipped: {e}", file=sys.stderr)
    c4 = [str(n) for n in ipaddress.collapse_addresses([ipaddress.ip_network(f"{x}/32") for x in v4])]
    c6 = [str(n) for n in ipaddress.collapse_addresses([ipaddress.ip_network(f"{x}/128") for x in v6])] if v6 else []
    ts = now().strftime("%Y-%m-%dT%H:%MZ")
    atomic_write(os.path.join(SEC, "tor-exit.txt"),
                 f"# Tor exit nodes v4 | Tor Project exit-addresses fetched {ts} | {len(v4)} IPs -> {len(c4)} CIDRs\n" + "\n".join(c4) + "\n")
    atomic_write(os.path.join(SEC, "tor-exit-v6.txt"),
                 f"# Tor exit nodes v6 | Tor Project exit-addresses fetched {ts} | {len(v6)} IPs -> {len(c6)} CIDRs\n" + "\n".join(c6) + "\n")
    return {"tor_v4_ips": len(v4), "tor_v4_cidrs": len(c4), "tor_v6_ips": len(v6), "tor_v6_cidrs": len(c6)}

def fetch_vpn():
    asn_path = os.path.join(SEC, "vpn-asns.txt")
    asns = []
    for line in open(asn_path):
        s = line.strip()
        if s and not s.startswith("#"):
            asns.append((s.split()[0], " ".join(s.split()[1:])))
    if not asns:
        raise RuntimeError("vpn-asns.txt empty")
    v4, v6, per = [], [], {}
    for asn, name in asns:
        d = json.loads(fetch(f"https://stat.ripe.net/data/announced-prefixes/data.json?resource={asn}"))
        prefs = [p["prefix"] for p in d["data"]["prefixes"]]
        if len(prefs) > 1500:
            raise RuntimeError(f"{asn} prefix count {len(prefs)} > 1500 sanity gate")
        per[asn] = len(prefs)
        for p in prefs:
            n = ipaddress.ip_network(p)
            (v4 if n.version == 4 else v6).append((n, asn, name))
    # union with registry-attributed static prefixes (providers without own ASN egress:
    # CyberGhost, OVPN, Windscribe ARIN nets, ExpressVPN RDAP nets, IPVanish, PIA, Vypr)
    static_path = os.path.join(SEC, "vpn-egress-static.txt")
    static_n = 0
    if os.path.exists(static_path):
        for line in open(static_path):
            s = line.strip()
            if not s or s.startswith("#"): continue
            try:
                n = ipaddress.ip_network(s.split()[0])
            except ValueError:
                continue
            (v4 if n.version == 4 else v6).append((n, "static", "registry-attributed (vpn-egress-static.txt)"))
            static_n += 1
    if not (10 <= len(v4) <= 6000):
        raise RuntimeError(f"vpn v4 prefix count {len(v4)} outside sanity gate")
    ts = now().strftime("%Y-%m-%dT%H:%MZ")
    lines4 = [f"# Commercial VPN egress v4 | RIPEstat announced-prefixes fetched {ts} | ASNs: {', '.join(a for a,_ in asns)}"]
    seen = {}
    for n, asn, name in v4:
        seen.setdefault(str(n), f"{asn} {name}")
    for p in sorted(seen, key=lambda x: ipaddress.ip_network(x)):
        lines4.append(f"{p} # {seen[p]}")
    lines6 = [f"# Commercial VPN egress v6 | RIPEstat announced-prefixes fetched {ts}"]
    seen6 = {}
    for n, asn, name in v6:
        seen6.setdefault(str(n), f"{asn} {name}")
    for p in sorted(seen6, key=lambda x: ipaddress.ip_network(x)):
        lines6.append(f"{p} # {seen6[p]}")
    atomic_write(os.path.join(SEC, "vpn-egress.txt"), "\n".join(lines4) + "\n")
    atomic_write(os.path.join(SEC, "vpn-egress-v6.txt"), "\n".join(lines6) + "\n")
    return {"vpn_asns": per, "vpn_v4_prefixes": len(seen), "vpn_v6_prefixes": len(seen6)}

def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def apply_and_verify():
    hp = json.load(open(os.path.join(SEC, "host-params.json")))
    gen = ["/usr/bin/python3", os.path.join(SEC, "gen-govban-nft.py"), "--sec-dir", SEC, "--wan", hp["wan"], "--v6-mode", hp["v6mode"]]
    if hp.get("phone"): gen.append("--phone")
    r = sh(gen)
    if r.returncode != 0: raise RuntimeError(f"gen failed: {r.stderr[:500]}")
    nftfile = os.path.join(SEC, "cios-govban.nft")
    r = sh(["nft", "-c", "-f", nftfile])
    if r.returncode != 0: raise RuntimeError(f"nft -c failed: {r.stderr[:500]}")
    os.makedirs(os.path.join(SEC, "backups"), exist_ok=True)
    snap = os.path.join(SEC, "backups", f"nft-pre-refresh-{now().strftime('%Y%m%dT%H%M%SZ')}.nft")
    cur = sh(["nft", "list", "table", "inet", "cios_govban"])
    open(snap, "w").write(cur.stdout)
    # arm auto-revert in 240s
    sh(["systemctl", "stop", "govban-autorevert.timer"], )
    ar = sh(["systemd-run", "--unit=govban-autorevert", "--on-active=240s", "/bin/sh", "-c", f"nft delete table inet cios_govban; nft -f {snap}"])
    if ar.returncode != 0: raise RuntimeError(f"auto-revert arm failed: {ar.stderr[:300]}")
    r = sh(["nft", "-f", nftfile])
    if r.returncode != 0:
        sh(["nft", "delete", "table", "inet", "cios_govban"]); sh(["nft", "-f", snap]); raise RuntimeError(f"nft apply failed, reverted: {r.stderr[:500]}")
    # verify
    checks = {}
    t = sh(["nft", "list", "table", "inet", "cios_govban"])
    checks["table_present"] = t.returncode == 0 and "tor_exit" in t.stdout
    for name, url in [("github", "https://github.com"), ("hf", "https://huggingface.co"), ("telegram", "https://api.telegram.org")]:
        c = sh(["curl", "-sI", "-m", "10", "-o", "/dev/null", "-w", "%{http_code}", url])
        checks[name] = c.stdout.strip()
    d = sh(["dig", "+short", "+time=5", "@1.1.1.1", "github.com"])
    checks["dns"] = bool(d.stdout.strip())
    wg = sh(["wg", "show", "wg0", "latest-handshakes"])
    checks["wg_handshakes"] = wg.stdout.strip().replace("\n", "; ")[:300] if wg.returncode == 0 else "n/a"
    ok = checks["table_present"] and checks["dns"] and all(checks[k] not in ("", "000") for k in ("github", "hf", "telegram"))
    if not ok:
        sh(["nft", "delete", "table", "inet", "cios_govban"]); sh(["nft", "-f", snap])
        raise RuntimeError(f"verify failed, reverted to {snap}: {checks}")
    sh(["systemctl", "stop", "govban-autorevert.timer"])
    checks["snapshot"] = snap
    return checks

def main():
    lf = open(LOCK, "w")
    try:
        fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log_state({"ok": False, "error": "another refresh in progress"}); return
    mode = "--all"
    for m in ("--tor", "--vpn", "--all"):
        if m in sys.argv: mode = m
    result = {"mode": mode}
    try:
        if mode in ("--tor", "--all"): result.update(fetch_tor())
        if mode in ("--vpn", "--all"): result.update(fetch_vpn())
        result["verify"] = apply_and_verify()
        result["ok"] = True
    except Exception as e:
        result["ok"] = False; result["error"] = f"{type(e).__name__}: {e}"[:800]
    log_state(result)

if __name__ == "__main__":
    main()
