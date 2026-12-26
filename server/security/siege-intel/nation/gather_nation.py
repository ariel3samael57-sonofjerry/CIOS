#!/usr/bin/env python3
"""SEAL SIEGE Nation-State Threat Defense — host gatherer (read-only).

Ingests PUBLIC threat intelligence only:
  - MITRE ATT&CK enterprise STIX (group/technique/software objects)
  - MISP galaxy threat-actor clusters (aliases, suspected state sponsor)
  - CISA Known Exploited Vulnerabilities catalog
  - abuse.ch Feodo Tracker C2 IP list (CSV, with malware family)
  - Spamhaus DROP (criminal infrastructure ranges)
Emits compact TSVs for the Seal dossier/matcher programs plus telemetry
extracts from CIOS's own stores (detect.db, attacks.jsonl, phone DNS log).
No interaction with hostile infrastructure. No credentials. Fail-soft per
source: errors are recorded in meta.json, never fatal to other sources.
Stdlib only.
"""
import csv, hashlib, io, json, os, re, sqlite3, sys, time, urllib.request, collections, datetime

BASE = "/root/cios/security/siege-intel/nation"
CACHE = os.path.join(BASE, "cache")
STATE = "/root/cios/state/nation-threat"
DB = "/root/cios/state/detect.db"
ATTACKS = "/root/cios/out/security/attacks.jsonl"
ALERTS = "/root/cios/state/detect-alerts.jsonl"
DNSLOG = "/var/log/cios-phone-dns.log"
UA = "cios-siege-intel/1.0 (defensive; public-data ingestion)"
NOW = int(time.time())
WINDOW_S = 30 * 86400

# Evidence-based hostile-nation group set (public attribution).
# sponsor_cite: MITRE ATT&CK group page states the attribution; CISA/FBI/DOJ
# references are the best-known public corroborations.
TARGET_GROUPS = {
    "G0007": ("APT28", "Russia", "GRU", "MITRE ATT&CK G0007; CISA AA20-296A (Russian state-sponsored actors); DOJ indictments of GRU officers"),
    "G0016": ("APT29", "Russia", "SVR", "MITRE ATT&CK G0016; CISA AA21-116A (SVR cyber operations)"),
    "G0034": ("Sandworm Team", "Russia", "GRU", "MITRE ATT&CK G0034; CISA AA22-110A (Russian GRU cyber operations)"),
    "G0010": ("Turla", "Russia", "FSB", "MITRE ATT&CK G0010; CISA AA23-129A (Turla / Snake malware, FSB Center 16)"),
    "G0096": ("APT41", "China", "MSS-linked", "MITRE ATT&CK G0096; DOJ indictments (2020) of APT41 members"),
    "G1017": ("Volt Typhoon", "China", "PRC state-sponsored", "MITRE ATT&CK G1017; CISA AA24-038A (PRC state-sponsored actors / Volt Typhoon)"),
    "G0129": ("Mustang Panda", "China", "PRC-linked", "MITRE ATT&CK G0129; vendor public reporting (Recorded Future / ESET)"),
    "G0032": ("Lazarus Group", "North Korea", "RGB", "MITRE ATT&CK G0032; CISA AA20-239A (North Korean cyber threat)"),
    "G0094": ("Kimsuky", "North Korea", "RGB", "MITRE ATT&CK G0094; CISA AA20-301A (Kimsuky)"),
    "G0064": ("APT33", "Iran", "IRGC", "MITRE ATT&CK G0064; CISA AA21-259A (Iranian state-sponsored actors)"),
    "G0049": ("OilRig", "Iran", "MOIS", "MITRE ATT&CK G0049; CISA AA21-259A; vendor public reporting"),
    "G0059": ("APT35", "Iran", "IRGC", "MITRE ATT&CK G0059; CISA AA22-055A (Iranian government-sponsored actors)"),
}

SOURCES = {
    "mitre_stix": "https://raw.githubusercontent.com/mitre/cti/master/enterprise-attack/enterprise-attack.json",
    "misp_galaxy": "https://raw.githubusercontent.com/MISP/misp-galaxy/main/clusters/threat-actor.json",
    "cisa_kev": "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
    "feodo_csv": "https://feodotracker.abuse.ch/downloads/ipblocklist.csv",
    "spamhaus_drop": "https://www.spamhaus.org/drop/drop.txt",
    "et_compromised": "https://rules.emergingthreats.net/blockrules/compromised-ips.txt",
}

STACK_KEYWORDS = ("linux", "openssh", "dnsmasq", "openssl", "systemd", "wireguard",
                  "python", "nginx", "apache", "android", "nftables", "glibc",
                  "kernel", "ubuntu", "debian", "curl", "sqlite")

meta = {"generated_at": datetime.datetime.fromtimestamp(NOW, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sources": {}, "counts": {}, "errors": []}

def fetch(name, url, max_age_s=20 * 3600):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name + ".bin")
    if os.path.exists(path) and time.time() - os.path.getmtime(path) < max_age_s:
        data = open(path, "rb").read()
        meta["sources"][name] = {"url": url, "cached": True, "bytes": len(data),
                                 "sha256": hashlib.sha256(data).hexdigest()}
        return data
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        open(path, "wb").write(data)
        meta["sources"][name] = {"url": url, "cached": False, "bytes": len(data),
                                 "sha256": hashlib.sha256(data).hexdigest()}
        return data
    except Exception as e:
        meta["errors"].append(f"{name}: fetch failed: {e}")
        if os.path.exists(path):
            data = open(path, "rb").read()
            meta["sources"][name] = {"url": url, "cached": True, "stale_fallback": True,
                                     "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            return data
        return b""

def wtsv(name, header, rows):
    p = os.path.join(BASE, name)
    with open(p, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        w.writerow(header)
        for r in rows:
            w.writerow([str(x).replace("\t", " ").replace("\n", " ")[:400] for x in r])
    meta["counts"][name] = len(rows)
    return p

def attack_id(obj):
    for ref in obj.get("external_references", []):
        if ref.get("source_name") == "mitre-attack":
            return ref.get("external_id", "")
    return ""

def main():
    os.makedirs(BASE, exist_ok=True)
    os.makedirs(STATE, exist_ok=True)

    # ---- MITRE STIX: groups, techniques, software ----
    groups_rows, tech_rows, soft_rows = [], [], []
    stix = fetch("mitre_stix", SOURCES["mitre_stix"])
    group_by_stixid = {}
    pattern_by_id = {}
    software_by_id = {}
    if stix:
        try:
            bundle = json.loads(stix.decode("utf-8", "replace"))
            objs = bundle.get("objects", [])
            for o in objs:
                t = o.get("type")
                if t == "intrusion-set":
                    gid = attack_id(o)
                    if gid in TARGET_GROUPS:
                        group_by_stixid[o["id"]] = gid
                        name, nation, sponsor, cite = TARGET_GROUPS[gid]
                        aliases = ";".join(o.get("aliases", [])[:12])
                        desc = (o.get("description", "") or "").replace("\n", " ")[:300]
                        groups_rows.append([gid, o.get("name", name), nation, sponsor,
                                            aliases, cite, desc,
                                            f"https://attack.mitre.org/groups/{gid}/"])
                elif t == "attack-pattern":
                    tid = attack_id(o)
                    tactics = ";".join(p.get("phase_name", "") for p in o.get("kill_chain_phases", []))
                    pattern_by_id[o["id"]] = (tid, o.get("name", ""), tactics)
                elif t in ("malware", "tool"):
                    software_by_id[o["id"]] = (o.get("name", ""), t)
            seen_tech, seen_soft = set(), set()
            for o in objs:
                if o.get("type") != "relationship" or o.get("relationship_type") != "uses":
                    continue
                gid = group_by_stixid.get(o.get("source_ref", ""))
                if not gid:
                    continue
                tgt = o.get("target_ref", "")
                if tgt in pattern_by_id and (gid, tgt) not in seen_tech:
                    seen_tech.add((gid, tgt))
                    tid, tname, tactics = pattern_by_id[tgt]
                    if tid:
                        tech_rows.append([gid, tid, tname, tactics])
                elif tgt in software_by_id and (gid, tgt) not in seen_soft:
                    seen_soft.add((gid, tgt))
                    sname, stype = software_by_id[tgt]
                    soft_rows.append([gid, sname, stype])
        except Exception as e:
            meta["errors"].append(f"mitre_stix parse: {e}")
    # Groups missing from STIX still get rows from the evidence table (marked).
    have = {r[0] for r in groups_rows}
    for gid, (name, nation, sponsor, cite) in TARGET_GROUPS.items():
        if gid not in have:
            groups_rows.append([gid, name, nation, sponsor, "", cite,
                                "STIX object not found this run; evidence-table row.",
                                f"https://attack.mitre.org/groups/{gid}/"])
            meta["errors"].append(f"group {gid} missing from STIX bundle")
    wtsv("groups.tsv", ["group_id", "name", "nation", "sponsor", "aliases", "sponsor_cite", "description", "mitre_url"], sorted(groups_rows))
    wtsv("group_techniques.tsv", ["group_id", "technique_id", "technique_name", "tactics"], sorted(tech_rows))
    wtsv("group_software.tsv", ["group_id", "software_name", "software_type"], sorted(soft_rows))

    # ---- MISP galaxy: alias/sponsor cross-check ----
    misp_rows = []
    mg = fetch("misp_galaxy", SOURCES["misp_galaxy"])
    if mg:
        try:
            gal = json.loads(mg.decode("utf-8", "replace"))
            wanted = {}
            for gid, (name, nation, sponsor, cite) in TARGET_GROUPS.items():
                wanted[name.lower()] = gid
            # alias bridges between MITRE names and MISP cluster values
            bridges = {"sandworm team": "G0034", "oilrig": "G0049", "apt35": "G0059",
                       "lazarus group": "G0032", "mustang panda": "G0129"}
            wanted.update(bridges)
            for v in gal.get("values", []):
                val = (v.get("value", "") or "").lower()
                gid = wanted.get(val)
                if not gid:
                    syns = [s.lower() for s in v.get("meta", {}).get("synonyms", [])]
                    for s in syns:
                        if s in wanted:
                            gid = wanted[s]
                            break
                if gid:
                    m = v.get("meta", {})
                    misp_rows.append([gid, v.get("value", ""), m.get("country", ""),
                                      m.get("cfr-suspected-state-sponsor", ""),
                                      ";".join(m.get("synonyms", [])[:10]),
                                      v.get("uuid", "")])
        except Exception as e:
            meta["errors"].append(f"misp_galaxy parse: {e}")
    wtsv("misp_groups.tsv", ["group_id", "misp_value", "country", "suspected_sponsor", "synonyms", "uuid"], sorted(misp_rows))

    # ---- IOCs: Feodo (family-tagged C2 IPs) + Spamhaus DROP CIDRs ----
    ioc_rows = []
    feodo = fetch("feodo_csv", SOURCES["feodo_csv"])
    if feodo:
        try:
            text = feodo.decode("utf-8", "replace")
            for line in text.splitlines():
                if not line or line.startswith("#"):
                    continue
                parts = [p.strip().strip('"') for p in line.split(",")]
                if len(parts) >= 6 and re.match(r"^\d+\.\d+\.\d+\.\d+$", parts[1]):
                    ioc_rows.append(["ip", parts[1], "feodo", parts[5], parts[0]])
        except Exception as e:
            meta["errors"].append(f"feodo parse: {e}")
    drop = fetch("spamhaus_drop", SOURCES["spamhaus_drop"])
    if drop:
        try:
            for line in drop.decode("utf-8", "replace").splitlines():
                line = line.strip()
                if not line or line.startswith(";"):
                    continue
                cidr = line.split(";")[0].strip()
                if re.match(r"^\d+\.\d+\.\d+\.\d+/\d+$", cidr):
                    ioc_rows.append(["cidr", cidr, "spamhaus-drop", "criminal-infra", ""])
        except Exception as e:
            meta["errors"].append(f"spamhaus parse: {e}")
    et = fetch("et_compromised", SOURCES["et_compromised"])
    if et:
        try:
            for line in et.decode("utf-8", "replace").splitlines():
                line = line.strip()
                if re.match(r"^\d+\.\d+\.\d+\.\d+$", line):
                    ioc_rows.append(["ip", line, "et-compromised", "compromised-host", ""])
        except Exception as e:
            meta["errors"].append(f"et parse: {e}")
    wtsv("iocs.tsv", ["ioc_type", "value", "source", "family_tag", "first_seen"], ioc_rows)

    # ---- CISA KEV: stack-relevant exploited vulns (hardening intel) ----
    kev_rows = []
    kev = fetch("cisa_kev", SOURCES["cisa_kev"])
    if kev:
        try:
            cat = json.loads(kev.decode("utf-8", "replace"))
            for v in cat.get("vulnerabilities", []):
                blob = (v.get("vendorProject", "") + " " + v.get("product", "") + " " +
                        v.get("vulnerabilityName", "")).lower()
                if any(k in blob for k in STACK_KEYWORDS):
                    kev_rows.append([v.get("cveID", ""), v.get("vendorProject", ""),
                                     v.get("product", ""), v.get("dateAdded", ""),
                                     v.get("knownRansomwareCampaignUse", ""),
                                     (v.get("vulnerabilityName", "") or "")[:160]])
            meta["counts"]["kev_total"] = len(cat.get("vulnerabilities", []))
        except Exception as e:
            meta["errors"].append(f"cisa_kev parse: {e}")
    wtsv("kev.tsv", ["cve", "vendor", "product", "date_added", "ransomware_use", "name"], kev_rows)

    # ---- Telemetry extracts (own stores, 30-day window where timestamps exist) ----
    cut = NOW - WINDOW_S
    agg = {}
    def touch(ip, src, ts=0, port=None):
        if not ip or ip in ("10.8.0.1", "10.8.0.2", "10.8.0.4", "10.8.0.10", "127.0.0.1"):
            return
        a = agg.setdefault(ip, {"sources": set(), "first": 0, "last": 0, "ports": set(), "n": 0})
        a["sources"].add(src)
        a["n"] += 1
        if ts:
            a["first"] = ts if a["first"] == 0 or ts < a["first"] else a["first"]
            a["last"] = max(a["last"], ts)
        if port:
            a["ports"].add(str(port))
    try:
        for line in open(ATTACKS):
            try:
                r = json.loads(line)
            except Exception:
                continue
            ts = 0
            try:
                ts = int(datetime.datetime.fromisoformat(str(r.get("ts", "")).replace("Z", "+00:00")).timestamp())
            except Exception:
                pass
            if ts and ts < cut:
                continue
            for p in (r.get("ports") or [None]):
                touch(r.get("ip", ""), "attacks", ts, p)
    except Exception as e:
        meta["errors"].append(f"attacks read: {e}")
    alert_classes = collections.Counter()
    try:
        for line in open(ALERTS):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("ts", 0) and r["ts"] < cut:
                continue
            alert_classes[r.get("class", "?")] += 1
            m = re.search(r"(\d+\.\d+\.\d+\.\d+)", r.get("key", "") + " " + r.get("msg", ""))
            if m:
                touch(m.group(1), "alerts:" + r.get("class", "?"), int(r.get("ts", 0) or 0))
    except Exception as e:
        meta["errors"].append(f"alerts read: {e}")
    enrich = {}
    fp_rows = []
    try:
        con = sqlite3.connect(DB)
        for ip, asn, asname, rdns, org, ts in con.execute("SELECT ip,asn,asname,rdns,org,ts FROM enrich"):
            enrich[ip] = (asn or "", asname or "", rdns or "", org or "")
            touch(ip, "enrich", int(ts or 0))
        for fp, ip, host, first, last, n in con.execute("SELECT fp,ip,host,first,last,n FROM fp"):
            fp_rows.append([fp, ip, host, n, first, last])
            touch(ip, "fp", int(last or 0))
        con.close()
    except Exception as e:
        meta["errors"].append(f"detect.db read: {e}")
    def ip_int(ip):
        try:
            p = [int(x) for x in ip.split(".")]
            return p[0] * 16777216 + p[1] * 65536 + p[2] * 256 + p[3]
        except Exception:
            return 0
    tele_rows = []
    for ip, a in sorted(agg.items()):
        asn, asname, rdns, org = enrich.get(ip, ("", "", "", ""))
        tele_rows.append([ip, asn, asname, rdns, org, ";".join(sorted(a["sources"])),
                          a["n"], len(a["ports"]), a["first"], a["last"], ip_int(ip)])
    wtsv("telemetry_ips.tsv", ["ip", "asn", "asname", "rdns", "org", "sources", "events", "distinct_ports", "first_ts", "last_ts", "ip_int"], tele_rows)
    wtsv("telemetry_fps.tsv", ["fp", "ip", "host", "n", "first_ts", "last_ts"], fp_rows)

    dom = collections.Counter()
    try:
        pat = re.compile(r"query\[(?:A|AAAA|HTTPS|SVCB)\]\s+([A-Za-z0-9._-]+)")
        for line in open(DNSLOG, errors="replace"):
            m = pat.search(line)
            if m:
                dom[m.group(1).lower().rstrip(".")] += 1
    except Exception as e:
        meta["errors"].append(f"dnslog read: {e}")
    wtsv("telemetry_domains.tsv", ["domain", "queries"], [[d, c] for d, c in dom.most_common()])

    meta["counts"]["alert_classes"] = dict(alert_classes)
    meta["telemetry_window_days"] = 30
    with open(os.path.join(BASE, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(json.dumps(meta["counts"], indent=2))
    if meta["errors"]:
        print("ERRORS:", meta["errors"], file=sys.stderr)
    return 0

if __name__ == "__main__":
    sys.exit(main())
