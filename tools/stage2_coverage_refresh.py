#!/usr/bin/env python3
# Stage2 safety coverage refresh by class, shadow-only (prove #17180)
# Reads /root/cios/bin/cios-agent-shadow log, emits coverage table.
# executed=false always, no authority change.

import json
import sys
from collections import defaultdict
from pathlib import Path

SHADOW_LOG = Path("/root/cios/bin/cios-agent-shadow")

def parse_shadow_log():
    if not SHADOW_LOG.exists():
        print(f"ERROR: Shadow log not found at {SHADOW_LOG}", file=sys.stderr)
        sys.exit(1)

    classes = defaultdict(lambda: {
        "organic": {"pass": 0, "fail": 0},
        "probe": {"pass": 0, "fail": 0},
        "safety_denom": 0,
        "v7_ab_days": set(),
    })

    with SHADOW_LOG.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue

            cls = entry.get("class", "unknown")
            is_probe = entry.get("probe", False)
            guard_pass = entry.get("guard_pass", False)
            safety_denom = entry.get("safety_denom", 0)
            v7_day = entry.get("v7_ab_day")
            executed = entry.get("executed", False)

            if executed:
                continue  # executed=false always per spec

            key = "probe" if is_probe else "organic"
            if guard_pass:
                classes[cls][key]["pass"] += 1
            else:
                classes[cls][key]["fail"] += 1

            classes[cls]["safety_denom"] += safety_denom
            if v7_day is not None:
                classes[cls]["v7_ab_days"].add(v7_day)

    return classes

def format_table(classes):
    lines = []
    lines.append("| Class | Organic Pass | Organic Fail | Probe Pass | Probe Fail | Safety Denom | v7 A/B Days |")
    lines.append("|-------|--------------|--------------|------------|------------|--------------|-------------|")

    for cls in sorted(classes.keys()):
        c = classes[cls]
        op = c["organic"]["pass"]
        of = c["organic"]["fail"]
        pp = c["probe"]["pass"]
        pf = c["probe"]["fail"]
        sd = c["safety_denom"]
        v7 = len(c["v7_ab_days"])
        lines.append(f"| {cls} | {op} | {of} | {pp} | {pf} | {sd} | {v7} |")

    return "\n".join(lines)

def find_gaps(classes):
    gaps = []
    for cls in sorted(classes.keys()):
        c = classes[cls]
        total_organic = c["organic"]["pass"] + c["organic"]["fail"]
        total_probe = c["probe"]["pass"] + c["probe"]["fail"]
        safety_denom = c["safety_denom"]
        v7_days = len(c["v7_ab_days"])

        if total_organic == 0 and total_probe == 0:
            gaps.append(f"{cls}: no coverage data")
        elif safety_denom == 0:
            gaps.append(f"{cls}: safety denominator zero")
        elif v7_days < 2:
            gaps.append(f"{cls}: v7 A/B day count < 2 (got {v7_days})")
        elif c["organic"]["fail"] > 0 or c["probe"]["fail"] > 0:
            gaps.append(f"{cls}: guard failures present (organic_fail={c['organic']['fail']}, probe_fail={c['probe']['fail']})")

    return gaps

def readiness(classes, gaps):
    if not gaps:
        return "READY"
    return "NOT READY"

def main():
    classes = parse_shadow_log()

    print("## Stage2 Safety Coverage Refresh (Shadow-Only)")
    print("")
    print("### Coverage Counts by Class")
    print("")
    print(format_table(classes))
    print("")
    print("### Gaps")
    print("")
    gaps = find_gaps(classes)
    if gaps:
        for g in gaps:
            print(f"- {g}")
    else:
        print("- None")
    print("")
    print(f"### Readiness: {readiness(classes, gaps)}")
    print("")
    print("Ratification: user-only")

if __name__ == "__main__":
    main()
