#!/usr/bin/env python3
"""Gov-ban verification probes via temp netns (run on host as root).
Tests input-chain drops (banned src), EXCLUDE pass, control pass, forward drops,
phone-simulation (src 10.8.0.10: DNS accept, isolation drops, NAT egress).
Usage: govban-probe.py --mil-ip IP [--state-ip IP] --tor-ip IP --vpn-ip IP [--guard-ip IP]
Prints JSON results. Cleans up netns/veth on exit."""
import subprocess, json, sys, re, socket, time

def argval(f, d=None):
    return sys.argv[sys.argv.index(f)+1] if f in sys.argv else d

def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def counters():
    r = sh(["nft", "list", "table", "inet", "cios_govban"])
    out = {}
    chain = None
    for line in r.stdout.splitlines():
        cm = re.search(r"chain (\w+)", line)
        if cm: chain = cm.group(1)
        m = re.search(r"@(\w+) counter packets (\d+) bytes (\d+) (drop|accept)", line)
        if m and chain: out[f"{chain}:{m.group(1)}:{m.group(4)}"] = int(m.group(2))
        m2 = re.search(r"saddr (10\.8\.0\.10|fd08::10).*counter packets (\d+).*?(accept|drop|masquerade)", line)
        if m2 and chain:
            k = f"{chain}:phone:{m2.group(1)}:{m2.group(3)}"
            out[k] = out.get(k, 0) + int(m2.group(2))  # sum udp+tcp DNS accepts etc.
        m3 = re.search(r"daddr @(\w+) counter packets (\d+) bytes (\d+) (drop|accept)", line)
        if m3 and chain: out[f"{chain}:daddr@{m3.group(1)}:{m3.group(4)}"] = int(m3.group(2))
    return out

_host_route_src = None
def ns_setup(src_ip, prefix="24", host_route=False):
    global _host_route_src
    sh(["ip", "netns", "del", "govtest"])
    sh(["ip", "link", "del", "veth0"])
    assert sh(["ip", "netns", "add", "govtest"]).returncode == 0
    assert sh(["ip", "link", "add", "veth0", "type", "veth", "peer", "name", "veth1"]).returncode == 0
    sh(["ip", "link", "set", "veth1", "netns", "govtest"])
    sh(["ip", "addr", "add", "198.51.100.254/24", "dev", "veth0"])
    sh(["ip", "link", "set", "veth0", "up"])
    sh(["ip", "netns", "exec", "govtest", "ip", "link", "set", "lo", "up"])
    sh(["ip", "netns", "exec", "govtest", "ip", "addr", "add", f"{src_ip}/{prefix}", "dev", "veth1"])
    sh(["ip", "netns", "exec", "govtest", "ip", "link", "set", "veth1", "up"])
    # gateway is off-link for non-198.51.100 srcs: add on-link /32 first
    sh(["ip", "netns", "exec", "govtest", "ip", "route", "add", "198.51.100.254/32", "dev", "veth1"])
    sh(["ip", "netns", "exec", "govtest", "ip", "route", "add", "default", "via", "198.51.100.254", "dev", "veth1"])
    if host_route:
        # return path for probe replies (else replies leave via WAN default route)
        sh(["ip", "route", "add", f"{src_ip}/32", "dev", "veth0"])
        _host_route_src = src_ip

def ns_teardown():
    global _host_route_src
    if _host_route_src:
        sh(["ip", "route", "del", f"{_host_route_src}/32", "dev", "veth0"])
        _host_route_src = None
    sh(["ip", "netns", "del", "govtest"])
    sh(["ip", "link", "del", "veth0"])

def ns_tcp(dst, port=22, timeout=3):
    code = (f"import socket,sys\ns=socket.socket(); s.settimeout({timeout})\n"
            f"try:\n s.connect(('{dst}',{port})); print('CONNECTED')\n"
            f"except ConnectionRefusedError: print('REFUSED')\n"
            f"except Exception as e: print('TIMEOUT:'+type(e).__name__)\n")
    r = sh(["ip", "netns", "exec", "govtest", "python3", "-c", code])
    return r.stdout.strip()

def ns_ping(dst, count=1, timeout=2):
    r = sh(["ip", "netns", "exec", "govtest", "ping", "-c", str(count), "-W", str(timeout), dst])
    return "1 received" in r.stdout or "bytes from" in r.stdout

def ns_dig(server, name="example.com"):
    r = sh(["ip", "netns", "exec", "govtest", "dig", "+short", "+time=3", f"@{server}", name])
    return bool(r.stdout.strip())

def delta(before, after, key):
    return after.get(key, 0) - before.get(key, 0)

results = {}
mil_ip = argval("--mil-ip"); state_ip = argval("--state-ip"); tor_ip = argval("--tor-ip"); vpn_ip = argval("--vpn-ip"); guard_ip = argval("--guard-ip"); dns_ip = argval("--dns-ip", "10.8.0.1"); no_phone = "--no-phone" in sys.argv
try:
    # INPUT probes via ICMP echo (host ufw may drop TCP/22 from veth; ICMP is
    # allowed by ufw before.rules and proves gov-layer pass/drop cleanly)
    for label, ip, key in [("mil_in", mil_ip, "gov_input:gov_mil:drop"),
                           ("state_in", state_ip, "gov_input:gov_state:drop"),
                           ("tor_in", tor_ip, "gov_input:tor_exit:drop"),
                           ("vpn_in", vpn_ip, "gov_input:vpn_egress:drop")]:
        if not ip: continue
        ns_setup(ip, host_route=True)
        b = counters(); p = ns_ping("198.51.100.254"); a = counters()
        results[label] = {"src": ip, "ping_reply": p, "counter_delta": delta(b, a, key), "pass": (not p) and delta(b, a, key) > 0}
        ns_teardown()
    # control src (TEST-NET, not banned): expect ICMP reply
    ns_setup("198.51.100.10")
    p = ns_ping("198.51.100.254")
    results["control_in"] = {"ping_reply": p, "pass": p}
    # EXCLUDE src: expect reply + exclude accept counter inc
    ns_teardown(); ns_setup("25.25.25.10", host_route=True)
    b = counters(); p = ns_ping("198.51.100.254"); a = counters()
    results["exclude_in"] = {"ping_reply": p, "counter_delta": delta(b, a, "gov_input:gov_exclude:accept"), "pass": p and delta(b, a, "gov_input:gov_exclude:accept") > 0}
    # FORWARD probes from control src: dst banned -> forward drop counter; dst exclude -> accept counter
    ns_teardown(); ns_setup("198.51.100.10")
    for label, dst, key in [("mil_fwd", mil_ip, "gov_forward:daddr@gov_mil:drop"),
                            ("state_fwd", state_ip, "gov_forward:daddr@gov_state:drop")]:
        if not dst: continue
        b = counters(); p = ns_ping(dst); a = counters()
        results[label] = {"dst": dst, "ping_reply": p, "counter_delta": delta(b, a, key), "pass": (not p) and delta(b, a, key) > 0}
    b = counters(); ns_ping("25.25.25.10"); a = counters()
    results["exclude_fwd"] = {"counter_delta": delta(b, a, "gov_forward:daddr@gov_exclude:accept"), "pass": delta(b, a, "gov_forward:daddr@gov_exclude:accept") > 0}
    # tor/vpn must NOT be forward-blocked: ping tor exit dst should egress (forward tor rules absent) - prove via tcpdump-free method: no tor counter exists in forward; check chain text
    t = sh(["nft", "list", "chain", "inet", "cios_govban", "gov_forward"]).stdout
    results["forward_no_torvpn"] = {"pass": "tor_exit" not in t and "vpn_egress" not in t}
    ns_teardown()
    # PHONE simulation src 10.8.0.10 (replies route via wg0 to real phone, so judge by counters)
    if no_phone:
        ns_teardown()
        print(json.dumps(results, indent=1))
        print("ALL_PASS" if all(v.get("pass") for v in results.values()) else "SOME_FAILED")
        sys.exit(0)
    ns_setup("10.8.0.10", "32")
    b = counters(); d = ns_dig(dns_ip); a = counters()
    dd = delta(b, a, "gov_input:phone:10.8.0.10:accept")
    results["phone_dns"] = {"dns_accept_delta": dd, "pass": dd > 0}
    b = counters(); r = ns_tcp("198.51.100.254", 22); a = counters()
    idd = delta(b, a, "gov_input:phone:10.8.0.10:drop")
    results["phone_isolation_input"] = {"tcp": r, "drop_delta": idd, "pass": r.startswith("TIMEOUT") and idd > 0}
    b = counters(); p = ns_ping("10.8.0.2"); a = counters()
    results["phone_isolation_mesh"] = {"ping_reply": p, "pass": not p}
    # EC2: real phone egress is via firewalld phoneEgress policy on wg0 ingress;
    # veth-simulated packets are dropped by docker FORWARD policy before NAT.
    # Judge EC2 by gov_forward phone-accept delta + policy presence in ruleset.
    ruleset = sh(["nft", "list", "ruleset"]).stdout
    egress_policy = ("phoneEgress" in ruleset) or ("10.8.0.10" in ruleset and "masquerade" in ruleset)
    b = counters(); p = ns_ping("1.1.1.1"); a = counters()
    nd = delta(b, a, "phone_nat:phone:10.8.0.10:masquerade")
    fd = delta(b, a, "gov_forward:phone:10.8.0.10:accept")
    results["phone_nat_egress"] = {"nat_delta": nd, "forward_accept_delta": fd, "egress_policy_present": egress_policy,
                                   "pass": nd > 0 or (fd > 0 and egress_policy)}
    if guard_ip:
        b = counters(); r = ns_tcp(guard_ip, 443, 5); a = counters()
        nd = delta(b, a, "phone_nat:phone:10.8.0.10:masquerade")
        fd = delta(b, a, "gov_forward:phone:10.8.0.10:accept")
        results["phone_tor_guard"] = {"guard": guard_ip, "nat_delta": nd, "forward_accept_delta": fd,
                                      "egress_policy_present": egress_policy,
                                      "pass": nd > 0 or (fd > 0 and egress_policy)}
    ns_teardown()
finally:
    ns_teardown()
print(json.dumps(results, indent=1))
print("ALL_PASS" if all(v.get("pass") for v in results.values()) else "SOME_FAILED")
