#!/usr/bin/env python3
"""Offline harness for diagnose.py: feeds the classifier saved failure
evidence from known CIOS queue cases and checks each gets the right
class + fix suggestion. No network, no DB writes, no git, no model calls.
Run from ~/cios/queue:  python3 test-diagnose.py
Exit 0 = all cases pass.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diagnose

Q = Path(__file__).resolve().parent
INFRA_SIG = (True, "10/10 recent repo runs failed in 3-5s")
SLOW_SIG = (False, "runs took 76s, 77s")

# (name, kwargs for classify, expected class, expected budget, must-contain substrings in what+fix+evidence)
CASES = [
    ("#58 CI-red + infra signal",
     {"result": "CI not green: AIOS=failure, AIOS=failure",
      "ci_signal": INFRA_SIG},
     "infra-ci", 0, ["minutes exhausted", "Hold the job"]),
    ("#265 CI-red + infra signal",
     {"result": "needs-review after 3 debug tries: CI not green: AIOS=failure, AIOS=failure",
      "ci_signal": INFRA_SIG},
     "infra-ci", 0, ["minutes exhausted", "Hold the job"]),
    ("#251 CI-red + infra signal",
     {"result": "CI not green: AIOS=failure, AIOS=failure",
      "ci_signal": INFRA_SIG},
     "infra-ci", 0, ["minutes exhausted", "Hold the job"]),
    ("#390 CI-red + junk text + infra signal (root cause wins)",
     {"result": ("CI not green: AIOS=failure, AIOS=failure (retry not before 11-23 11:12 EST); "
                 "auto-debug patch: Junk: diff does not apply: error: No valid patches in input "
                 "(allow with \"--allow-empty\") | patch --fuzz=3: patch: **** Only garbage was found in the patch input."),
      "ci_signal": INFRA_SIG},
     "infra-ci", 0, ["minutes exhausted", "Hold the job"]),
    ("#390 same result, no CI signal (honest fallback)",
     {"result": "CI not green: AIOS=failure, AIOS=failure",
      "ci_signal": None},
     "test-failure", 3, ["no run data"]),
    ("#390 apply.err alone (garbage patch)",
     {"result": "",
      "bundle_text": ("error: No valid patches in input (allow with \"--allow-empty\")\n"
                      " | patch --fuzz=3: patch: **** Only garbage was found in the patch input.")},
     "junk-patch", 1, ["not a usable patch", "smaller context"]),
    ("#372 git conflict lang/skynet",
     {"result": ("error: RuntimeError: ['git', '-C', '/home/ec2-user/cios/queue/work/CIOS'] rc=128: "
                 "error: unable to write file 'lang/skynet' mode 100644: Directory not empty "
                 "(retry not before 11-18 02:20 EST); auto-debug patch: Junk: no safe changed paths")},
     "patch-format", 1, ["lang/skynet", "under 'lang/skynet/'"]),
    ("#382 git conflict contrib/ai-lang",
     {"result": ("error: RuntimeError: ['git', '-C', '/home/ec2-user/cios/queue/work/CIOS'] rc=128: "
                 "error: unable to write file 'contrib/ai-lang' mode 100644: Directory not empty")},
     "patch-format", 1, ["contrib/ai-lang", "under 'contrib/ai-lang/'"]),
    ("#387 git conflict contrib/ai-lang",
     {"result": ("needs-review after 3 debug tries: error: RuntimeError: ['git', '-C', "
                 "'/home/ec2-user/cios/queue/work/CIOS'] rc=128: error: unable to write file "
                 "'contrib/ai-lang' mode 100644: Directory not empty; auto-debug: retry with smaller context")},
     "patch-format", 1, ["contrib/ai-lang"]),
    ("real CI failure (slow runs, 76s) is NOT infra",
     {"result": "CI not green: AIOS=failure, AIOS=failure",
      "ci_signal": SLOW_SIG},
     "test-failure", 3, ["CI ran the tests", "host gate"]),
    ("host gate failure names the failing test",
     {"result": "unusable model output: host gate failed: lang/skynet pytest: rc=1 1 failed, 59 passed, 1 skipped",
      "bundle_text": "FAILED lang/skynet/tests/test_web3_rpc.py::test_rpc_timeout\nlang/skynet pytest: rc=1"},
     "test-failure", 3, ["test_web3_rpc.py::test_rpc_timeout"]),
    ("host gate shell test failure",
     {"result": "unusable model output: host gate failed: tests/ip-checksum.sh: rc=1",
      "bundle_text": "tests/ip-checksum.sh: rc=1 vector 3 mismatch"},
     "test-failure", 3, ["tests/ip-checksum.sh"]),
    ("toolchain missing",
     {"result": "error: RuntimeError: solc: command not found"},
     "toolchain-missing", 1, ["cios-toolchain"]),
    ("prompt too large",
     {"result": "error: prompt exceeds max context length"},
     "prompt-too-large", 1, ["split the job"]),
    ("unknown failure",
     {"result": "error: Something completely unexpected happened at step 7"},
     "unknown", 2, ["human review"]),
]


def run_case(name, kwargs, want_class, want_budget, substrings):
    d = diagnose.classify(**kwargs)
    blob = (d["what"] + " | " + d["fix"] + " | " + d["evidence"]).lower()
    problems = []
    if d["class"] != want_class:
        problems.append("class=%s, want %s" % (d["class"], want_class))
    if d["debug_budget"] != want_budget:
        problems.append("budget=%s, want %s" % (d["debug_budget"], want_budget))
    for s in substrings:
        if s.lower() not in blob:
            problems.append("missing %r" % s)
    status = "PASS" if not problems else "FAIL: " + "; ".join(problems)
    print("%-55s -> %-18s budget=%d  %s" % (name, d["class"], d["debug_budget"], status))
    if problems:
        print("     what: %s" % d["what"])
        print("     fix:  %s" % d["fix"])
        print("     ev:   %s" % d["evidence"])
    return not problems


def main():
    ok = True
    for name, kwargs, want_class, want_budget, substrings in CASES:
        ok &= run_case(name, kwargs, want_class, want_budget, substrings)

    # Real run-dir evidence (read-only; skip if the dirs are gone).
    rd = Q / "runs" / "2026-11-23T104004-ET-q390"
    if rd.is_dir():
        d = diagnose.classify("CI not green: AIOS=failure, AIOS=failure",
                              run_dir=rd, ci_signal=INFRA_SIG)
        good = d["class"] == "infra-ci"
        print("%-55s -> %-18s budget=%d  %s" % ("#390 real run dir + infra signal",
                                                d["class"], d["debug_budget"],
                                                "PASS" if good else "FAIL"))
        ok &= good
        d = diagnose.classify("unusable model output: diff does not apply", run_dir=rd)
        good = d["class"] == "junk-patch"
        print("%-55s -> %-18s budget=%d  %s" % ("#390 real run dir apply.err (garbage)",
                                                d["class"], d["debug_budget"],
                                                "PASS" if good else "FAIL"))
        ok &= good
    else:
        print("real run-dir cases skipped (dir gone)")

    # Legacy mapping + markdown format.
    good = diagnose.LEGACY["infra-ci"] == "CI/env" and diagnose.LEGACY["junk-patch"] == "model output bad"
    print("%-55s %s" % ("legacy class mapping", "PASS" if good else "FAIL"))
    ok &= good
    md = diagnose.format_markdown(diagnose.classify("CI not green: AIOS=failure", ci_signal=INFRA_SIG))
    good = all(s in md for s in ("## Diagnosis", "- Class: `infra-ci`", "- What failed:", "- Evidence:", "- Fix:"))
    print("%-55s %s" % ("format_markdown sections", "PASS" if good else "FAIL"))
    ok &= good

    print("\n%d cases, %s" % (len(CASES) + 4, "ALL PASS" if ok else "FAILURES PRESENT"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
