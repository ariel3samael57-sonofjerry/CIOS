#!/usr/bin/env python3
"""Fast, offline failure diagnosis for CIOS queue jobs.

Runs BEFORE any model-backed auto-debug. Classifies a failure from the
actual error text, CI output, and git return codes, and says what to do
about it. No model calls and no network here: the CI signal (whether
Actions is failing fast repo-wide) is computed by the caller, which owns
the GitHub helper, and passed in as ci_signal.

Classes and what they mean for retries:
  infra-ci           CI failed fast on every recent run: GitHub Actions
                     minutes exhausted or an outage. Debugging cannot help.
  patch-format       git apply / checkout failed: bad paths, corrupt patch,
                     or a file/directory conflict. One corrected retry.
  junk-patch         the model reply was not a usable patch at all
                     (garbage, empty, no diff). One retry, smaller context.
  test-failure       host gate / unit tests / a real CI run failed. Names
                     the failing test when it can. Normal debug budget.
  toolchain-missing  a required tool/compiler is not installed.
  prompt-too-large   the prompt exceeded model limits.
  model-output-bad   model replied but unusable for another reason.
  unknown            nothing matched; needs human eyes.

A diagnosis is a dict: class, what (one line), evidence (the key error
line), fix (one line), retries_help, debug_budget (max model-backed
debug attempts worth spending), hold (keep the job out of the debug
queue), fail_streak (whether it counts toward global backoff),
prompt_hint (extra instruction for the model diagnose prompt) and
failing_test (for test-failure).
"""
from __future__ import annotations

import re
from pathlib import Path

CLASSES = ("infra-ci", "patch-format", "junk-patch", "test-failure",
           "toolchain-missing", "prompt-too-large", "model-output-bad",
           "unknown")

# A real AIOS run takes >=60s (checkout + build + test). Minutes-exhausted
# or outage runs die in ~3-5s. 30s sits far from both.
FAST_FAIL_SEC = 30
# Of the last REPO_SAMPLE repo-wide runs, this many failing fast means the
# outage/minutes exhaustion is repo-wide, not one bad PR.
REPO_SAMPLE = 5
REPO_FAST_FAIL_MIN = 3

# Max model-backed debug attempts worth spending, per class.
DEBUG_BUDGET = {
    "infra-ci": 0,
    "patch-format": 1,
    "junk-patch": 1,
    "test-failure": 3,
    "toolchain-missing": 1,
    "prompt-too-large": 1,
    "model-output-bad": 2,
    "unknown": 2,
}

# Legacy names used by autodebug's model prompt / pattern store.
LEGACY = {
    "infra-ci": "CI/env",
    "patch-format": "patch-format",
    "junk-patch": "model output bad",
    "test-failure": "test failure",
    "toolchain-missing": "toolchain-missing",
    "prompt-too-large": "prompt too large",
    "model-output-bad": "model output bad",
    "unknown": "model output bad",
}

_DIR_CONFLICT = re.compile(r"unable to write file '([^']+)'[^:\n]*: Directory not empty")
_JUNK = re.compile(
    r"Only garbage was found in the patch input|No valid patches in input|"
    r"no safe changed paths|reply has no unified diff|no unified diff|"
    r"model returned the identical answer|empty candidate")
_PATCH = re.compile(
    r"diff does not apply|corrupt patch|patch failed|does not exist in index|"
    r"already exists in index|unable to create file|is a directory|"
    r"Not a directory|3-way merge|rc=128")
_GATE_FAIL = re.compile(
    r"host gate failed|\d+ failed|FAILED \S+|AssertionError|"
    r"tests? failed|host freestanding compile: .* failed \[")
_TOOLCHAIN = re.compile(
    r"command not found|not found in PATH|ModuleNotFoundError|"
    r"needs? a (compiler|toolchain)|toolchain-missing|"
    r"\b(rustc|cargo|g\+\+|solc|nasm|tsc|qemu-system-x86)\b.*not found")
_PROMPT_BIG = re.compile(r"prompt exceeds|prompt too large|context length|16384|60000")
_MODEL_BAD = re.compile(r"timed out|ERROR llm|unusable model|identical answer")


def _one_line(text, n=220):
    return " ".join((text or "").split())[:n].strip()


def _evidence_line(patterns, texts):
    """First line matching any pattern, searching texts in priority order."""
    for text in texts:
        for ln in (text or "").splitlines():
            for rx in patterns:
                if rx.search(ln):
                    return ln.strip()
    return ""


def _read_run_files(run_dir):
    """Small evidence files from a run dir. Never the big bundle."""
    out = {}
    rd = Path(run_dir) if run_dir else None
    if rd and rd.is_dir():
        for name in ("ci.txt", "apply.err", "host-gate.log"):
            p = rd / name
            if p.is_file():
                try:
                    out[name] = p.read_text(errors="replace")
                except Exception:
                    out[name] = ""
    return out


def _failing_test(result, gate_log, bundle_text=""):
    text = "\n".join((result or "", gate_log or "", bundle_text or ""))
    m = re.search(r"(?m)^FAILED (\S+)", text)
    if m:
        return m.group(1)
    m = re.search(r"host freestanding compile: .* failed \[([^\]]+)\]", text)
    if m:
        return "compile: " + m.group(1)[:120]
    m = re.search(r"(?m)^(\S+\.sh): rc=[1-9]", text)
    if m:
        return m.group(1)
    m = re.search(r"(?m)^(\S+test\S+\.py): rc=[1-9]", text)
    if m:
        return m.group(1)
    m = re.search(r"host gate failed: ([^;\n]{0,120})", text)
    if m:
        return m.group(1).strip()
    return ""


def _diag(cls, what, evidence, fix, retries_help=True, hold=False,
          fail_streak=True, prompt_hint="", failing_test=""):
    return {
        "class": cls,
        "what": what,
        "evidence": _one_line(evidence),
        "fix": fix,
        "retries_help": retries_help,
        "debug_budget": DEBUG_BUDGET.get(cls, 2),
        "hold": hold,
        "fail_streak": fail_streak,
        "prompt_hint": prompt_hint,
        "failing_test": failing_test,
    }


def classify(result, run_dir=None, ci_signal=None, bundle_text=""):
    """Classify a job failure.

    result: the job's result string. run_dir: the run dir (ci.txt,
    apply.err, host-gate.log are read for evidence). ci_signal: None, or
    (is_infra, evidence) from the worker's Actions check -- True when
    Actions is failing fast repo-wide. bundle_text: optional full
    failure bundle (used by the legacy heuristic path).
    """
    result = result or ""
    bundle_text = bundle_text or ""
    files = _read_run_files(run_dir)
    ci_txt = files.get("ci.txt", "")
    apply_err = files.get("apply.err", "")
    gate_log = files.get("host-gate.log", "")
    # Priority order for evidence: the result string first, then the small
    # run files, then the (large, noisy) bundle.
    texts = [result, ci_txt, apply_err, gate_log, bundle_text]
    hay = "\n".join(texts)

    # The result string is the job's recorded failure. A ci.txt in the run
    # dir is corroboration, not the failure itself: a job that died at the
    # patch stage can sit next to a red ci.txt from its earlier CI attempt,
    # and the patch failure is the thing to diagnose. So rules 1-3 only
    # fire when the RESULT says CI failed.
    ci_red = bool(re.search(r"CI not green|CI: red", result, re.I))
    ci_line = _evidence_line([re.compile(r"CI not green.*", re.I),
                              re.compile(r"^red:.*", re.M)], texts)

    # 1. CI failed fast repo-wide: minutes exhausted or an outage.
    # Debugging cannot help; hold the job and keep it off the fail streak.
    if ci_red and ci_signal and ci_signal[0]:
        ev = (ci_line + " | " + (ci_signal[1] or "")) if ci_line else (ci_signal[1] or "")
        return _diag(
            "infra-ci",
            what="GitHub Actions failed fast on every recent run (minutes exhausted or outage)",
            evidence=ev,
            fix="Hold the job; do not debug. Re-check when Actions runs take over 60s again.",
            retries_help=False, hold=True, fail_streak=False)

    # 2. CI ran for real and failed: a genuine test failure in CI.
    if ci_red and ci_signal is not None and not ci_signal[0]:
        ev = (ci_line + " | " + (ci_signal[1] or "")) if ci_line else (ci_signal[1] or "")
        return _diag(
            "test-failure",
            what="CI ran the tests and failed",
            evidence=ev,
            fix="Reproduce with the host gate locally; CI job logs are not readable with this token.",
            prompt_hint="CI ran for real and failed; the failure is in the code or tests, not the infrastructure. Reproduce it with the host gate and fix the failing test.")

    # 3. CI red but no run data: be honest about what we do not know.
    if ci_red and ci_signal is None:
        return _diag(
            "test-failure",
            what="CI failed; no run data available to tell infra from a real failure",
            evidence=ci_line,
            fix="Check the Actions runs for this PR: a seconds-long failure means minutes/outage, a minutes-long one means a real test failure.")

    # 4. The patch creates a file where a directory already exists.
    # (--check passes because it never writes files; the real apply dies
    # with rc=128. This is the #372/#382/#387 failure mode.)
    m = _DIR_CONFLICT.search(hay)
    if m:
        path = m.group(1)
        return _diag(
            "patch-format",
            what="patch creates file '%s' but a directory already exists there" % path,
            evidence=m.group(0),
            fix="regenerate the patch with new files under '%s/' (or write the files directly)" % path,
            prompt_hint="The patch failed because it creates '%s' as a file, but '%s' is already a directory. Emit a diff whose new files live INSIDE '%s/'. Do not create a file named '%s'." % (path, path, path, path))

    # 5. The model reply was not a usable patch at all.
    m = _JUNK.search(hay)
    if m:
        return _diag(
            "junk-patch",
            what="model output was not a usable patch",
            evidence=_evidence_line([re.compile(re.escape(m.group(0)))], texts) or m.group(0),
            fix="retry once with a smaller context and a strict unified-diff-only instruction",
            prompt_hint="The previous reply was not a usable patch. Reply with ONLY a unified git diff (--- a/ / +++ b/), no prose, no explanation.")

    # 6. Host gate / unit tests failed. Name the failing test when possible.
    if _GATE_FAIL.search(result + "\n" + gate_log + "\n" + ci_txt):
        ft = _failing_test(result, gate_log, bundle_text)
        ev = _evidence_line([re.compile(r"host gate failed.*"),
                             re.compile(r"\d+ failed.*"),
                             re.compile(r"FAILED \S+.*"),
                             re.compile(r".*failed \[.*")], texts)
        what = "test failed: %s" % ft if ft else "host gate / unit tests failed"
        fix = ("fix only what makes %s pass, then re-run the host gate" % ft
               if ft else "fix the failing test, then re-run the host gate")
        return _diag("test-failure", what=what, evidence=ev, fix=fix,
                     prompt_hint=("The failing test is %s. Fix only what makes it pass; do not rewrite unrelated code." % ft) if ft else "",
                     failing_test=ft)

    # 7. Other git apply / patch problems.
    m = _PATCH.search(hay)
    if m:
        return _diag(
            "patch-format",
            what="patch did not apply cleanly",
            evidence=_evidence_line([re.compile(re.escape(m.group(0)))], texts) or m.group(0),
            fix="regenerate a recountable unified diff with correct paths; if it still fails, write the files directly",
            prompt_hint="The patch did not apply. Emit a recountable unified diff (--- a/ / +++ b/) with exact context lines copied from the current files.")

    # 8. Generic unusable model output.
    if re.search(r"unusable model output", result, re.I):
        return _diag(
            "junk-patch",
            what="model output was not usable",
            evidence=_evidence_line([re.compile(r"unusable model output.*", re.I)], texts),
            fix="retry once with a smaller context and a strict unified-diff-only instruction",
            prompt_hint="The previous reply was not usable. Reply with ONLY a unified git diff (--- a/ / +++ b/), no prose.")

    # 9. A required tool/compiler is missing.
    m = _TOOLCHAIN.search(hay)
    if m:
        return _diag(
            "toolchain-missing",
            what="a required tool is not installed (%s)" % m.group(0)[:80],
            evidence=_evidence_line([re.compile(re.escape(m.group(0)))], texts) or m.group(0),
            fix="install the missing tool via ~/cios/bin/cios-toolchain (allowlist only)")

    # 10. The prompt was too large for the model.
    if _PROMPT_BIG.search(hay):
        return _diag(
            "prompt-too-large",
            what="prompt exceeded model limits",
            evidence=_evidence_line([_PROMPT_BIG], texts),
            fix="split the job or shrink the context to one target file")

    # 11. Model replied but unusable for another reason.
    if _MODEL_BAD.search(hay):
        return _diag(
            "model-output-bad",
            what="model output was unusable",
            evidence=_evidence_line([_MODEL_BAD], texts),
            fix="retry with a smaller context and a strict diff-only instruction")

    # 12. Nothing matched.
    return _diag(
        "unknown",
        what="failure did not match any known pattern",
        evidence=_one_line(result.splitlines()[0] if result.splitlines() else ""),
        fix="needs human review; see the run log")


def format_markdown(diag):
    """Diagnosis section for the job outcome file."""
    lines = ["## Diagnosis",
             "- Class: `%s`" % diag["class"],
             "- What failed: %s" % diag["what"]]
    if diag.get("evidence"):
        lines.append("- Evidence: `%s`" % diag["evidence"].replace("`", "'"))
    lines.append("- Fix: %s" % diag["fix"])
    if diag.get("failing_test"):
        lines.append("- Failing test: `%s`" % diag["failing_test"])
    return "\n".join(lines)
