#!/usr/bin/env python3
"""SEAL SIEGE Nation-State Threat Defense — weekly report.

Reads state dir (dossiers.jsonl, match-summary.json, matches.jsonl,
countermeasures.json, meta.json) and writes a dated weekly report MD to
/root/cios/state/nation-threat/reports/ plus a Telegram summary via
tg-notify. Read-only over matcher outputs; proposes nothing new.
"""
import json, os, subprocess, sys, datetime

STATE = "/root/cios/state/nation-threat"
BASE = "/root/cios/security/siege-intel/nation"
TG = "/root/cios/bin/tg-notify"

def load_json(p, default):
    try:
        return json.load(open(p))
    except Exception:
        return default

def main():
    now = datetime.datetime.utcnow()
    stamp = now.strftime("%Y-%m-%d")
    summary = load_json(os.path.join(STATE, "match-summary.json"), {})
    meta = load_json(os.path.join(BASE, "meta.json"), {})
    counter = load_json(os.path.join(STATE, "countermeasures.json"), {"proposals": []})
    dossiers = []
    try:
        for line in open(os.path.join(STATE, "dossiers.jsonl")):
            if line.strip():
                dossiers.append(json.loads(line))
    except Exception:
        pass
    matches = []
    try:
        for line in open(os.path.join(STATE, "matches.jsonl")):
            if line.strip():
                matches.append(json.loads(line))
    except Exception:
        pass

    cov = summary.get("coverage", {})
    m = summary.get("matches", {})
    sight = summary.get("technique_sightings", {})
    sector = summary.get("dafna_sector", {})

    out = []
    out.append(f"# OTAN — Nation-State Cyber Defense Report — {stamp}")
    out.append("")
    out.append("OTAN (SEAL SIEGE nation-state cyber defense program). Public-source attribution only; "
               "confidence-labeled; all countermeasures are proposals under guarded apply.")
    out.append("")
    out.append("## Posture")
    out.append(f"- DAFNA OTAN sector level: **{sector.get('level', 'unknown')}**")
    out.append(f"- Matcher coverage: {cov.get('telemetry_ips', 0)} telemetry IPs, "
               f"{cov.get('telemetry_domains', 0)} domains vs {cov.get('ioc_ips', 0)} IOC IPs + "
               f"{cov.get('ioc_cidrs', 0)} IOC CIDRs + {cov.get('ioc_domains', 0)} IOC domains")
    out.append(f"- Matches: {m.get('total', 0)} total ({m.get('high', 0)} high, {m.get('medium', 0)} medium); "
               f"nation-attributed: {m.get('nation_attributed', 0)}; criminal-infra: {m.get('criminal_infra', 0)}")
    out.append(f"- Technique sightings (weak evidence, monitor rung): {summary.get('technique_sightings_total', 0)}")
    for tid, n in sorted(sight.items(), key=lambda kv: -kv[1]):
        out.append(f"  - {tid}: {n} sources")
    out.append(f"- Stack-relevant CISA KEV entries tracked: {cov.get('kev_stack', 0)} "
               f"(of {meta.get('counts', {}).get('kev_total', '?')} total KEV)")
    out.append("")
    out.append("## Group dossiers tracked")
    for d in dossiers:
        out.append(f"- {d.get('group_id')} {d.get('name')} — {d.get('nation')} ({d.get('sponsor')}): "
                   f"{len(d.get('techniques_observable', []))} observable techniques, "
                   f"{d.get('techniques_unobservable_count', 0)} unobservable")
    out.append("")
    out.append("## Matches this cycle")
    real = [x for x in matches if x.get("kind") != "technique"]
    if not real:
        out.append("- No IOC matches in telemetry this cycle (clean result with coverage above).")
    for x in real[:30]:
        out.append(f"- {x.get('subject')} kind={x.get('kind')} score={x.get('score')} "
                   f"attribution={x.get('attribution')} groups={x.get('group_candidates')} "
                   f"ladder={x.get('ladder')}")
    out.append("")
    out.append("## Countermeasure proposals")
    props = counter.get("proposals", [])
    out.append(f"- {len(props)} proposals (all propose-only; guarded apply path; PROTECT-colliding rejected by construction)")
    for p in props[:20]:
        out.append(f"  - {p.get('target')} kind={p.get('kind')} ladder={p.get('ladder')} status={p.get('status')}")
    out.append("")
    out.append("## Intel freshness")
    out.append(f"- Gatherer generated_at: {meta.get('generated_at', 'unknown')}")
    for name, s in (meta.get("sources") or {}).items():
        out.append(f"  - {name}: {s.get('url', '')} bytes={s.get('bytes', 0)} cached={s.get('cached', '?')}")
    if meta.get("errors"):
        out.append(f"- Gatherer errors: {meta['errors']}")
    out.append("")
    out.append("Honest limits: residential/SOHO proxying defeats IP reputation; technique "
               "overlap alone never attributes; Feodo/Spamhaus/ET sets are criminal-infra "
               "heavy — nation attribution requires family->MITRE-software linkage or corroboration.")

    os.makedirs(os.path.join(STATE, "reports"), exist_ok=True)
    path = os.path.join(STATE, "reports", f"nation-report-{stamp}.md")
    open(path, "w").write("\n".join(out) + "\n")

    tg = (f"[OTAN] Weekly nation-threat report {stamp}: sector={sector.get('level', '?')} "
          f"matches={m.get('total', 0)} nation-attributed={m.get('nation_attributed', 0)} "
          f"sightings={summary.get('technique_sightings_total', 0)} proposals={len(props)}. "
          f"Report: {path}")
    try:
        subprocess.run([TG, tg], timeout=60, capture_output=True, text=True)
    except Exception as e:
        print(f"tg-notify failed (quiet): {e}", file=sys.stderr)
    print(f"nation_report: wrote {path}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
