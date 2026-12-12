#!/usr/bin/env python3
"""Verdict + scorecard generators for failed forex families. Numbers read from
executed harness results JSONs at run time; gate FAIL => no sleeve built."""
import json, os, sys

BASE = os.environ.get("FOREXBOT_BASE", "/root/cios/forexbot")
OUT = os.environ.get("FOREXBOT_OUT", os.path.join(BASE, "out"))

def load(name):
    with open(os.path.join(OUT, name)) as fh:
        return json.load(fh)

def row(key, v):
    o = v["oos"]
    return (f"| {key} | {o['n']} | {o['PF']} | {o['expR']} | {v.get('pos_windows')}/5 "
            f"| ${o['net']:,.2f} | {'PASS' if v.get('pass') else 'FAIL'} |")

def verdict(md_name, title, results_file, keys, note):
    res = load(results_file)
    lines = [f"# {title}", "",
             "Hard-gated sleeve verdict, generated from executed harness results "
             f"({results_file}). Gate: pooled OOS expR>0 AND PF>=1.3 AND >=3/5 windows positive.",
             "", "| construction | n | PF | expR | pos windows | net | gate |",
             "|---|---|---|---|---|---|---|"]
    lines += [row(k, res[k]) for k in keys]
    all_fail = all(not res[k].get("pass") for k in keys)
    lines += ["", note, ""]
    if all_fail:
        lines += ["**Verdict: NO-BUILD.** Every construction failed the pre-registered gate, "
                  "so no paper sleeve was built and nothing trades on this family. "
                  "Building a sleeve for a failed family would itself be a gate violation. "
                  "Paper-only; strategy config, guards, keys, and wallets untouched.", ""]
    else:
        lines += ["**Verdict: gate passed for at least one construction — sleeve go/no-go "
                  "is Adam's decision. Nothing built by this script.**", ""]
    path = os.path.join(OUT, md_name)
    with open(path, "w") as fh:
        fh.write("\n".join(lines))
    print("WROTE", path)
    return all_fail

def scorecard(md_name, title, sections, closeout=False):
    lines = [f"# {title}", "",
             "Generated from executed harness results JSONs. Criterion-3 tracker: "
             "a family earns a weekly scorecard row only from computed OOS results; "
             "failed families stay listed as FAIL with no sleeve.", ""]
    for results_file, keys in sections:
        res = load(results_file)
        lines += [f"## {results_file}", "",
                  "| construction | n | PF | expR | pos windows | net | gate |",
                  "|---|---|---|---|---|---|---|"]
        lines += [row(k, res[k]) for k in keys if k in res]
        lines.append("")
    if closeout:
        lines += ["## Combined close-out", "",
                  "Five family directions tested under one pre-registered gate — EMA "
                  "(EXP-1..5), Donchian, Asia-range session, carry (incl. carry-native), "
                  "family C NR7 — none passed. Proof bar stands at 1/6 (drawdown only). "
                  "Strategy-family search pauses pending Adam's direction (genuinely new "
                  "mechanism or new data); the EMA paper bot keeps accumulating trades "
                  "toward criterion 1. Paper-only throughout.", ""]
    path = os.path.join(OUT, md_name)
    with open(path, "w") as fh:
        fh.write("\n".join(lines))
    print("WROTE", path)

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "carry-native-scorecard"
    if which in ("all", "fam2-verdict"):
        verdict("fam2-sleeve-verdict-2026-12-11.md", "FAM2 sleeve verdict (Donchian + session)",
                "fam2-results-2026-12-11.json", ["famA", "famB"],
                "Both second-family constructions failed; Donchian was the closer of the two.")
    if which in ("all", "carry-verdict"):
        verdict("carry-sleeve-verdict-2026-12-11.md", "Carry sleeve verdict",
                "carry-results-2026-12-11.json", ["carry_primary"],
                "Financing income was real but spot/spread losses ate it; per-unit financing computed from the pinned rates snapshot.")
    if which in ("all", "carry-native-verdict"):
        verdict("carry-native-sleeve-verdict-2026-12-11.md", "Carry-native sleeve verdict",
                "carry-native-results-2026-12-11.json", ["carry_native_primary"],
                "PF cleared 1.3 but only 2/5 windows positive at 0.19 trades/week — frequency and window structure fail the gate.")
    if which in ("all", "famc-verdict"):
        verdict("famc-sleeve-verdict-2026-12-11.md", "Family C NR7 sleeve verdict",
                "famc-results-2026-12-11.json", ["famC"],
                "NR7 compression-expansion failed on PF, weaker than the EMA baseline and Donchian.")
    if which in ("all", "fam2-scorecard"):
        scorecard("fam2-weekly-scorecard.md", "FAM2 weekly scorecard",
                  [("fam2-results-2026-12-11.json", ["calibration", "famA", "famB"])])
    if which in ("all", "carry-scorecard"):
        scorecard("carry-scorecard-2026-12-11.md", "Carry scorecard",
                  [("carry-results-2026-12-11.json",
                    ["calibration", "carry_primary", "carry_median_markup",
                     "carry_no_guards", "carry_price_only"])])
    if which in ("all", "carry-native-scorecard"):
        scorecard("carry-native-scorecard-2026-12-11.md", "Carry-native scorecard",
                  [("carry-native-results-2026-12-11.json",
                    ["calibration", "carry_native_primary", "carry_native_median_markup",
                     "carry_native_no_guards", "carry_native_price_only"])])
    if which in ("all", "famc-scorecard"):
        scorecard("famc-scorecard-2026-12-11.md", "Family C scorecard + combined close-out",
                  [("fam2-results-2026-12-11.json", ["calibration", "famA", "famB"]),
                   ("carry-results-2026-12-11.json", ["carry_primary"]),
                   ("carry-native-results-2026-12-11.json", ["carry_native_primary"]),
                   ("famc-results-2026-12-11.json", ["famC", "famC_inside", "famC_buf"])],
                  closeout=True)
