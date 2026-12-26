#!/usr/bin/env python3
"""Compare Recon shadow output vs (a) Python re-implementation of the same
rules (parity) and (b) live detect-alerts classes (agreement). Writes report."""
import json, collections, re, sys

BASE = "/root/cios/security/recon-shadow"
ALERTS = "/root/cios/state/detect-alerts.jsonl"

agg = json.load(open(f"{BASE}/aggregates.json"))
stats = json.load(open(f"{BASE}/collector-stats.json"))
by_ip = {r["ip"]: r for r in agg}
shadow = [r for r in agg if r["in_shadow"]]

def py_classify(r):
    if r["scanner"]: return "known-scanner"
    if r["govban"] > 0: return "govban-hit"
    if r["canary"] > 0: return "canary-touch"
    if r["ports"] >= 5: return "scan"
    if r["attempts"] >= 10 and r["ports"] >= 3: return "scan"
    if r["ssh"] >= 3: return "auth-probe"
    if r["attempts"] >= 1: return "unknown-attempt"
    return "unclassified"

def live_rules_classify(r):
    # classifier.py attempt priority, on shadow aggregates (no hosts>=2 data:
    # attacks.jsonl is Contabo-only, so the multi-host scan trigger cannot fire)
    if r["canary"] > 0: return "canary-touch"
    if r["ports"] >= 5: return "scan"
    if r["ssh"] >= 3: return "auth-probe"
    if r["scanner"]: return "known-scanner"
    return "unknown-attempt"

# --- parse Recon output ---
recon = {}
counts = {}
total = findings_n = None
for line in open(f"{BASE}/recon-output.txt"):
    line = line.strip()
    m = re.match(r"^(known-scanner|govban-hit|canary-touch|scan|auth-probe|unknown-attempt|unclassified) (\S+) (\d+) (\d+)(?: (\S+))?$", line)
    if m:
        recon[m.group(2)] = m.group(1); continue
    m = re.match(r"^COUNT (\S+) (\d+)$", line)
    if m: counts[m.group(1)] = int(m.group(2)); continue
    if line.startswith("TOTAL "): total = int(line.split()[1])
    if line.startswith("FINDINGS "): findings_n = int(line.split()[1])

pyv = {r["ip"]: py_classify(r) for r in shadow}
parity_dis = [(ip, recon.get(ip), pyv[ip]) for ip in pyv if recon.get(ip) != pyv[ip]]
parity_agree = len(pyv) - len(parity_dis)

# --- live detect-alerts verdicts (latest class per IP; conduct-ban is an
# action record, possible-c2/campaign are not per-IP attempt classes) ---
live = {}
live_raw_counts = collections.Counter()
for line in open(ALERTS):
    line = line.strip()
    if not line: continue
    r = json.loads(line)
    live_raw_counts[r.get("class")] += 1
    key = r.get("key", "")
    for pre in ("unknown-", "scan-", "scanner-", "authprobe-", "canary-", "canary-token-"):
        if key.startswith(pre):
            live[key[len(pre):]] = r.get("class"); break

CLASSES = ["known-scanner", "govban-hit", "canary-touch", "scan", "auth-probe", "unknown-attempt", "unclassified"]
recon_counts = collections.Counter(recon.values())
py_counts = collections.Counter(pyv.values())
live_counts = collections.Counter(live.values())

overlap = [ip for ip in live if ip in recon]
agree = [ip for ip in overlap if recon[ip] == live[ip]]
disagree = [ip for ip in overlap if recon[ip] != live[ip]]
live_only = [ip for ip in live if ip not in recon]

def cause(ip):
    r = by_ip.get(ip)
    rv, lv = recon.get(ip), live.get(ip)
    if r is None:
        return "data gap: IP alerted by live classifier but absent from attacks/ban aggregates"
    if not r["in_shadow"]:
        return "data gap: IP capped out of the 1,500-row shadow set"
    if rv == "govban-hit":
        return "rule gap: shadow adds govban-hit class; live classifier has no GOVBAN class"
    if lv == "unknown-attempt" and rv == "scan":
        if r["ports"] >= 5:
            return ("data/window gap: shadow aggregates 7 days (ports=%d) vs live per-run "
                    "window aggregation (classifier saw <5 ports in its window)" % r["ports"])
        return "rule gap: shadow scan extension (attempts>=10 & ports>=3) has no live equivalent"
    if rv == "known-scanner" and lv == "scan":
        return "rule gap: shadow checks known-scanner before scan; live checks scan first"
    if rv == "canary-touch" and lv != "canary-touch":
        return ("data gap: shadow canary = any hit on canary ports in attacks.jsonl; live "
                "canary requires collector canary/nft events on contabo in its window")
    if lv == "canary-touch" and rv != "canary-touch":
        return "data gap: live canary event not present as canary-port hit in attacks.jsonl window"
    if rv == "auth-probe" or lv == "auth-probe":
        return ("data gap: shadow ssh = port-22 hits in attacks.jsonl; live sshn counts "
                "collector kind=ssh auth events")
    return "rule gap: rule sets differ (see method)"


# --- live rules applied to the SAME shadow aggregates: isolates rule-gap
# from window/data-gap in the Recon-vs-live disagreement ---
live_rules = {r["ip"]: live_rules_classify(r) for r in shadow}
lr_counts = collections.Counter(live_rules.values())
lr_vs_recon_dis = [ip for ip in live_rules if live_rules[ip] != recon.get(ip)]
lr_vs_live_overlap = [ip for ip in live if ip in live_rules]
lr_vs_live_agree = [ip for ip in lr_vs_live_overlap if live_rules[ip] == live[ip]]

runtime = open(f"{BASE}/runtime.txt").read().strip() if __import__("os").path.exists(f"{BASE}/runtime.txt") else "n/a"
check_ev = open(f"{BASE}/check.txt").read().strip() if __import__("os").path.exists(f"{BASE}/check.txt") else "n/a"

L = []
L.append("# Recon Shadow Classifier — First Run Report (2026-12-11)")
L.append("")
L.append("Read-only shadow: Recon classified real telemetry; no firewall, systemd, or ban state was changed. Output compared against current tooling.")
L.append("")
L.append("## Method")
L.append("")
L.append("- Program: `/root/cios/security/recon-shadow/classifier.recon` (Recon 0.6, `python3 recon.py run classifier.recon`), data injected via `use \"data.recon\"` (Recon has no file IO / argv).")
L.append("- Collector (`collector.py`, host Python) aggregated the last 7 days of `attacks.jsonl` (%d of %d lines in window), all `ban-hits.jsonl` (%d GOVBAN drops), and scanner evidence from `detect.db` enrich (%d rows) using classifier.py's exact `KNOWN_SCANNERS_ASN` {398324, 398705, 394627, 399629} and `KNOWN_SCANNERS_RDNS` list, plus any `known-scanner` IPs in `detect-alerts.jsonl` (%d). Per IP: attempts, distinct ports, port-22 count, canary-port hits (classifier.py `CANARY_PORTS`), GOVBAN hits + normalized tier (1→T1, 2→T2), scanner flag, services, first/last ts." % (stats["attacks_in_7d_window"], stats["attacks_total_lines"], stats["ban_hits"], stats["enrich_rows"], stats["alert_scanner_ips"]))
L.append("- Distinct source IPs: %d; shadow set capped at %d (interesting IPs first: govban/scanner/canary/attempts≥3/ports≥3/alerted, then attempts desc); %d capped out." % (stats["distinct_ips"], stats["shadow_ips"], stats["capped_out"]))
L.append("- Recon rules (priority): known-scanner (scanner) → govban-hit (govban>0, tier in flag) → canary-touch (canary>0) → scan (ports≥5, or attempts≥10 & ports≥3) → auth-probe (ssh≥3) → unknown-attempt (attempts≥1). Live `classifier.py` priority is canary-token → canary-touch → scan (ports≥5 OR hosts≥2) → auth-probe (ssh≥3) → known-scanner → unknown-attempt, with no GOVBAN class and no attempts-based scan rule. Known divergences are intentional per spec and measured below.")
L.append("- Comparisons: (a) parity — Python re-implementation of the identical shadow rules on the same aggregates; (b) agreement — live `detect-alerts.jsonl` per-IP classes (latest per IP; `conduct-ban` is an action record and `possible-c2`/`campaign` are not per-IP attempt classes, excluded from the per-IP comparison).")
L.append("")
L.append("## Run evidence")
L.append("")
L.append("- `recon.py check classifier.recon`: %s" % check_ev)
L.append("- `recon.py run classifier.recon`: exit 0; wall time: %s" % runtime)
L.append("- Recon TOTAL=%s, FINDINGS=%s (flag() called for every non-unknown verdict)." % (total, findings_n))
L.append("")
L.append("## Counts per class")
L.append("")
L.append("| class | Recon (shadow, %d IPs) | Python same-rules | live detect-alerts (per-IP, %d IPs) |" % (len(recon), len(live)))
L.append("|---|---|---|---|")
for c in CLASSES:
    L.append("| %s | %d | %d | %d |" % (c, recon_counts.get(c, 0), py_counts.get(c, 0), live_counts.get(c, 0)))
L.append("")
L.append("Live detect-alerts raw class counts (all %d lines incl. action records): %s" % (sum(live_raw_counts.values()), dict(live_raw_counts)))
L.append("")
L.append("## Agreement")
L.append("")
L.append("- **Recon vs Python same-rules (parity): %d/%d = %.2f%%** (%d disagreements)." % (parity_agree, len(pyv), 100.0 * parity_agree / max(len(pyv), 1), len(parity_dis)))
if parity_dis:
    for ip, rv, pv in parity_dis[:50]:
        L.append("  - parity disagreement %s: Recon=%s Python=%s" % (ip, rv, pv))
L.append("- **Recon vs live classifier (overlap %d IPs): %d agree = %.1f%%**; %d disagree; %d live-alerted IPs not in the shadow set." % (len(overlap), len(agree), 100.0 * len(agree) / max(len(overlap), 1), len(disagree), len(live_only)))
L.append("")
L.append("## Disagreements (Recon vs live)")
L.append("")
if disagree:
    L.append("| IP | Recon | live | attempts | ports | ssh | canary | govban/tier | scanner | likely cause |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for ip in sorted(disagree):
        r = by_ip.get(ip, {})
        L.append("| %s | %s | %s | %s | %s | %s | %s | %s/%s | %s | %s |" % (
            ip, recon.get(ip), live.get(ip), r.get("attempts"), r.get("ports"), r.get("ssh"),
            r.get("canary"), r.get("govban"), r.get("tier"), r.get("scanner"), cause(ip)))
else:
    L.append("None.")
L.append("")
if live_only:
    L.append("Live-alerted IPs absent from shadow verdicts:")
    for ip in sorted(live_only):
        r = by_ip.get(ip)
        why = "not in aggregates" if r is None else ("capped out" if not r["in_shadow"] else "in shadow set but no Recon line (bug)")
        L.append("- %s live=%s (%s)" % (ip, live[ip], why))
    L.append("")

L.append("## Rule-gap vs window-gap decomposition")
L.append("")
L.append("Applying the live classifier's exact priority/rules to the same 7-day shadow aggregates (hosts>=2 trigger unobservable: attacks.jsonl is Contabo-only) gives: %s." % dict(lr_counts))
L.append("- Live-rules-on-shadow-data vs Recon verdicts: %d/%d differ — this is the pure rule-gap component (govban-hit class, scan extension attempts>=10&ports>=3, scanner-before-scan priority)." % (len(lr_vs_recon_dis), len(live_rules)))
L.append("- Live-rules-on-shadow-data vs actual live alerts on overlap (%d IPs): %d agree = %.1f%% — the residual disagreement is the window/data-gap component: the live classifier aggregates per 5-minute run window from collector events (nft/ssh/canary kinds across hosts), while the shadow aggregates 7 days of ufw-blocked events. MODAT scanner IPs accumulate 22-168 distinct ports over 7 days but <5 in any single live window, hence live=unknown-attempt vs shadow=scan." % (len(lr_vs_live_overlap), len(lr_vs_live_agree), 100.0*len(lr_vs_live_agree)/max(len(lr_vs_live_overlap),1)))
L.append("- Canary divergence: shadow canary-touch=%d IPs (any hit on classifier.py CANARY_PORTS in ufw data; top canary ports in attacks.jsonl: 23, 443, 3389, 8080). Live fired canary-touch once, because its canary input is collector canary/nft events, not the ufw attack log — different telemetry pipeline, not a Recon error." % recon_counts.get("canary-touch",0))
L.append("- GOVBAN artifact: ban-hits.jsonl contains 20 OUT-direction drops with src=77.216.221.30 (Contabo's own IP, dst in banned ranges); the shadow faithfully flags it govban-hit/MIL. A production version should exclude dir=OUT self-rows in the collector.")
L.append("")
L.append("## Recon expressiveness limits hit (exact constructs)")
L.append("")
L.append("- No dynamic map keys / no index or field assignment: `m[\"a\"] = 1` and `m.a = 2` both fail with `assignment target must be a name`. Per-class counters therefore use six separate variables instead of a counts map; per-IP state accumulation inside Recon is impossible (collector pre-aggregates).")
L.append("- No `break`/`continue`: `break` fails as `unknown name break`. Early-exit loops must be structured with if/else chains (done here via else-if priority chain).")
L.append("- No substring/split/regex/`in` operator: `substr(...)` → `unknown name substr`; `3 in xs` → parse error `expected ), found in`. All tokenization (IP fields, tier normalization, scanner rDNS matching) happens in the host collector; Recon receives only numbers/bools/short strings. Character indexing `s[1]` and `len(s)` do work.")
L.append("- Missing map field is a hard error (`unknown field b`), so every data row must carry every field (collector emits uniform rows).")
L.append("- No file IO / argv / JSON: data enters only via `use \"data.recon\"` executing a sibling file; output is print-only (findings via `flag()` + `findings()`, rendered with `str()`).")
L.append("- Division is float (`7 / 2` → 3.5); no integer-division operator — avoided here (counts only).")
L.append("- While-loop guard 100,000 iterations: not approached (single for-loop over %d rows)." % len(recon))
L.append("- A 1,500-row list literal parses and runs in ~0.43s (probe); no parser limit hit at cap size.")
L.append("")
L.append("## Notes / findings about current tooling (observed, not changed)")
L.append("")
L.append("- The bulk of live `unknown-attempt` alerts are MODAT scanner infrastructure (`*.scanner.modat.io`, ASN 209334/201401). classifier.py's scanner lists do not include MODAT's ASN or the `scanner.modat.io` rDNS pattern, so the live classifier labels them unknown-attempt; the shadow faithfully reproduces this (scanner=false) because it uses the same lists.")
L.append("- Live `scan` also fires on hosts≥2; `attacks.jsonl` is Contabo-only, so that trigger is unobservable in shadow data (data gap, by construction).")
L.append("- `ban-hits.jsonl` mixes tier encodings (ints 1/2 and MIL/STATE/TOR/VPN); collector normalizes 1→T1, 2→T2. GOVBAN src IPs largely do not overlap attack IPs, so govban-hit verdicts come mostly from ban-only rows.")
L.append("")
L.append("## Files")
L.append("")
L.append("- `/root/cios/security/recon-shadow/collector.py`, `classifier.recon`, `compare.py`, `data.recon`, `aggregates.json`, `recon-output.txt`, `report-2026-12-11.md`")

open(f"{BASE}/report-2026-12-11.md", "w").write("\n".join(L) + "\n")
print("parity %d/%d  live-overlap agree %d/%d  disagree %d  live-only %d" % (
    parity_agree, len(pyv), len(agree), len(overlap), len(disagree), len(live_only)))
for ip in sorted(disagree):
    print("DISAGREE %s recon=%s live=%s :: %s" % (ip, recon.get(ip), live.get(ip), cause(ip)))
