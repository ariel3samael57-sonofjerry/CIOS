#!/usr/bin/env python3
"""CIOS gov-ban nft generator v2 (2026-12-11 expansion: MIL + STATELOCAL + Tor/VPN input-only).
Reads gov-ip-banlist.txt + tor-exit*.txt + vpn-egress*.txt from sec dir.
PROTECT/EXCLUDE always win: overlaps are subtracted from ban sets and reported.
Usage: gen-govban-nft-v2.py [--sec-dir DIR] [--phone] [--wan eth0] [--v6-mode nat|reject]
       [--protect-extra CIDR ...] [--protect-extra-file FILE] [--out FILE]"""
import ipaddress, datetime, sys, hashlib, os, json

def argval(flag, default=None):
    return sys.argv[sys.argv.index(flag)+1] if flag in sys.argv else default

SEC = argval("--sec-dir", "/root/cios/security")
PHONE = "--phone" in sys.argv
WAN = argval("--wan", "eth0")
V6MODE = argval("--v6-mode", "nat")
OUT = argval("--out", os.path.join(SEC, "cios-govban.nft"))
extra = [sys.argv[i+1] for i, a in enumerate(sys.argv) if a == "--protect-extra"]
pef = argval("--protect-extra-file", os.path.join(SEC, "protect-extra.txt"))
if pef and os.path.exists(pef):
    for line in open(pef):
        s = line.strip()
        if s and not s.startswith("#"):
            extra.append(s.split()[0])

def parse_banlist(path):
    tier = None
    sets = {"exclude": [], "tier1": [], "tier2": [], "tier1v6": [], "mil": [], "milv6": [], "state": [], "statev6": [], "protect": []}
    for line in open(path):
        s = line.strip()
        if s.startswith("## EXCLUDE"): tier = "exclude"; continue
        if s.startswith("## TIER1-V6"): tier = "tier1v6"; continue
        if s.startswith("## MIL-V6"): tier = "milv6"; continue
        if s.startswith("## MIL"): tier = "mil"; continue
        if s.startswith("## STATELOCAL-V6"): tier = "statev6"; continue
        if s.startswith("## STATELOCAL"): tier = "state"; continue
        if s.startswith("## TIER1"): tier = "tier1"; continue
        if s.startswith("## TIER2"): tier = "tier2"; continue
        if s.startswith("## PROTECTED"): tier = "protect"; continue
        if s.startswith("##"): tier = None; continue
        if not s: continue
        if s.startswith("# PROTECT"): sets["protect"].append(s.split()[2]); continue
        if s.startswith("#"): continue
        tok = s.split()[0]
        if tok == "EXCLUDE": sets["exclude"].append(s.split()[1]); continue
        if tier in sets: sets[tier].append(tok)
    return sets

def read_cidrs(fname):
    p = os.path.join(SEC, fname)
    out = []
    if os.path.exists(p):
        for line in open(p):
            s = line.strip()
            if s and not s.startswith("#"):
                out.append(s.split()[0])
    return out

def nets(v):
    return [ipaddress.ip_network(x) for x in v]

def subtract(base, minus):
    """base, minus: lists of networks (same version). Returns collapsed remainder."""
    result = list(base)
    for m in minus:
        new = []
        for n in result:
            if n.version != m.version or not n.overlaps(m):
                new.append(n)
            elif n.subnet_of(m):
                pass
            else:
                new.extend(n.address_exclude(m))
        result = new
    return list(ipaddress.collapse_addresses(result)) if result else []

sets = parse_banlist(os.path.join(SEC, "gov-ip-banlist.txt"))
sets["protect"] += extra
tor4 = read_cidrs("tor-exit.txt"); tor6 = read_cidrs("tor-exit-v6.txt")
vpn4 = read_cidrs("vpn-egress.txt"); vpn6 = read_cidrs("vpn-egress-v6.txt")

N = {k: nets(v) for k, v in sets.items()}
protect4 = [n for n in N["protect"] if n.version == 4]
exclude4 = [n for n in N["exclude"] if n.version == 4]
safe4 = protect4 + exclude4
safe6 = [n for n in N["protect"] if n.version == 6]

report = {}
def clean(name, raw, minus):
    before = list(ipaddress.collapse_addresses(raw)) if raw else []
    after = subtract(before, minus)
    removed = subtract(before, after) if after else before
    report[name] = {"before": len(before), "after": len(after),
                    "subtracted_addrs": sum(n.num_addresses for n in removed)}
    return after

# Tier/mil/state: subtract PROTECT only; EXCLUDE carve-outs win via accept-first chain order (v1 semantics, avoids fragmenting 25/8).
tier1 = clean("tier1", N["tier1"], protect4)
tier2 = clean("tier2", N["tier2"], protect4)
mil = clean("mil", N["mil"], protect4 + tier1 + tier2)
state = clean("state", N["state"], protect4 + tier1 + tier2 + mil)
tier1v6 = clean("tier1v6", N["tier1v6"], safe6)
milv6 = clean("milv6", N["milv6"], safe6 + tier1v6)
statev6 = clean("statev6", N["statev6"], safe6 + tier1v6 + milv6)
tor = clean("tor_exit", nets(tor4), safe4)
torv6 = clean("tor_exit_v6", nets(tor6), safe6)
vpn = clean("vpn_egress", nets(vpn4), safe4)
vpnv6 = clean("vpn_egress_v6", nets(vpn6), safe6)

def setdef(name, typ, lst):
    if lst:
        return f'    set {name} {{ type {typ}; flags interval; elements = {{ {", ".join(str(n) for n in lst)} }} }}'
    return f'    set {name} {{ type {typ}; flags interval; }}'

def droprules(setname, label, fam="ip", direction="saddr"):
    return (f'        {fam} {direction} @{setname} limit rate 10/minute log prefix "GOVBAN-{label} "\n'
            f'        {fam} {direction} @{setname} counter drop\n')

phone_input = """
        ip saddr 10.8.0.10 udp dport 53 counter accept
        ip saddr 10.8.0.10 tcp dport 53 counter accept
        ip6 saddr fd08::10 udp dport 53 counter accept
        ip6 saddr fd08::10 tcp dport 53 counter accept
""" if PHONE else ""
phone_input_drop = """
        ip saddr 10.8.0.10 counter drop
        ip6 saddr fd08::10 counter drop
""" if PHONE else ""
if PHONE and V6MODE == "reject":
    phone_forward = f"""
        ip saddr 10.8.0.10 ip daddr 10.8.0.0/24 counter drop
        ip6 saddr fd08::10 ip6 daddr fd08::/64 counter drop
        ip saddr 10.8.0.10 oifname "{WAN}" counter accept
        ip6 saddr fd08::10 oifname "{WAN}" counter reject with icmpv6 type admin-prohibited
"""
    phone_nat = f"""
    chain phone_nat {{
        type nat hook postrouting priority srcnat; policy accept;
        ip saddr 10.8.0.10 oifname "{WAN}" counter masquerade
    }}
"""
elif PHONE:
    phone_forward = f"""
        ip saddr 10.8.0.10 ip daddr 10.8.0.0/24 counter drop
        ip6 saddr fd08::10 ip6 daddr fd08::/64 counter drop
        ip saddr 10.8.0.10 oifname "{WAN}" counter accept
        ip6 saddr fd08::10 oifname "{WAN}" counter accept
"""
    phone_nat = f"""
    chain phone_nat {{
        type nat hook postrouting priority srcnat; policy accept;
        ip saddr 10.8.0.10 oifname "{WAN}" counter masquerade
        ip6 saddr fd08::10 oifname "{WAN}" counter masquerade
    }}
"""
else:
    phone_forward = ""; phone_nat = ""

sha = hashlib.sha256()
for f in ["gov-ip-banlist.txt", "tor-exit.txt", "tor-exit-v6.txt", "vpn-egress.txt", "vpn-egress-v6.txt"]:
    p = os.path.join(SEC, f)
    if os.path.exists(p): sha.update(open(p, "rb").read())
ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%MZ")

nft = f"""# CIOS gov-ban live ruleset v2 - generated {ts} sha256 {sha.hexdigest()} phone={PHONE} wan={WAN} v6mode={V6MODE}
# Sets: exclude/protect accept first; tier1/tier2/mil/state drop in+out+forward; tor/vpn drop INPUT ONLY (phone Tor Browser unaffected).
# Rollback: nft delete table inet cios_govban (or govban-restore.sh <snapshot>)
table inet cios_govban
flush table inet cios_govban
table inet cios_govban {{
{setdef("gov_exclude","ipv4_addr",list(ipaddress.collapse_addresses(exclude4)))}
{setdef("gov_protect","ipv4_addr",list(ipaddress.collapse_addresses(protect4)))}
{setdef("gov_tier1","ipv4_addr",tier1)}
{setdef("gov_tier2","ipv4_addr",tier2)}
{setdef("gov_mil","ipv4_addr",mil)}
{setdef("gov_state","ipv4_addr",state)}
{setdef("gov_tier1_v6","ipv6_addr",tier1v6)}
{setdef("gov_mil_v6","ipv6_addr",milv6)}
{setdef("gov_state_v6","ipv6_addr",statev6)}
{setdef("tor_exit","ipv4_addr",tor)}
{setdef("tor_exit_v6","ipv6_addr",torv6)}
{setdef("vpn_egress","ipv4_addr",vpn)}
{setdef("vpn_egress_v6","ipv6_addr",vpnv6)}
    chain gov_input {{
        type filter hook input priority -10; policy accept;
        iifname "lo" accept
{phone_input}{phone_input_drop}        ip saddr 10.8.0.0/24 counter accept
        ct state established,related accept
        ip saddr @gov_exclude counter accept
        ip saddr @gov_protect counter accept
{droprules("gov_tier1","T1-IN")}{droprules("gov_tier2","T2-IN")}{droprules("gov_mil","MIL-IN")}{droprules("gov_state","STATE-IN")}{droprules("gov_tier1_v6","T1V6-IN","ip6")}{droprules("gov_mil_v6","MILV6-IN","ip6")}{droprules("gov_state_v6","STATEV6-IN","ip6")}{droprules("tor_exit","TOR-IN")}{droprules("tor_exit_v6","TORV6-IN","ip6")}{droprules("vpn_egress","VPN-IN")}{droprules("vpn_egress_v6","VPNV6-IN","ip6")}    }}
    chain gov_output {{
        type filter hook output priority -10; policy accept;
        oifname "lo" accept
        ip daddr 10.8.0.0/24 counter accept
        ct state established,related accept
        ip daddr @gov_exclude counter accept
        ip daddr @gov_protect counter accept
{droprules("gov_tier1","T1-OUT","ip","daddr")}{droprules("gov_tier2","T2-OUT","ip","daddr")}{droprules("gov_mil","MIL-OUT","ip","daddr")}{droprules("gov_state","STATE-OUT","ip","daddr")}{droprules("gov_tier1_v6","T1V6-OUT","ip6","daddr")}{droprules("gov_mil_v6","MILV6-OUT","ip6","daddr")}{droprules("gov_state_v6","STATEV6-OUT","ip6","daddr")}    }}
    chain gov_forward {{
        type filter hook forward priority -10; policy accept;
        ct state established,related accept
        ip saddr @gov_exclude counter accept
        ip daddr @gov_exclude counter accept
        ip saddr @gov_tier1 counter drop
        ip daddr @gov_tier1 counter drop
        ip saddr @gov_tier2 counter drop
        ip daddr @gov_tier2 counter drop
        ip saddr @gov_mil counter drop
        ip daddr @gov_mil counter drop
        ip saddr @gov_state counter drop
        ip daddr @gov_state counter drop
        ip6 saddr @gov_tier1_v6 counter drop
        ip6 daddr @gov_tier1_v6 counter drop
        ip6 saddr @gov_mil_v6 counter drop
        ip6 daddr @gov_mil_v6 counter drop
        ip6 saddr @gov_state_v6 counter drop
        ip6 daddr @gov_state_v6 counter drop
{phone_forward}        ip saddr 10.8.0.0/24 counter accept
        ip daddr 10.8.0.0/24 counter accept
    }}{phone_nat}
}}
"""
open(OUT, "w").write(nft)
counts = {"exclude": len(exclude4), "protect": len(protect4), "tier1": len(tier1), "tier2": len(tier2),
          "mil": len(mil), "state": len(state), "tier1v6": len(tier1v6), "milv6": len(milv6), "statev6": len(statev6),
          "tor": len(tor), "torv6": len(torv6), "vpn": len(vpn), "vpnv6": len(vpnv6)}
print(json.dumps({"written": OUT, "phone": PHONE, "counts": counts, "subtractions": report, "sha": sha.hexdigest()[:12]}))
