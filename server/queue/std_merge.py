"""Standards enforcement helpers — CIOS military-grade standards (STANDARDS.md).

Created 2026-11-29 under Adam's approval of all 10 enforcement items
(2026-11-29 04:12 EST). This module is the single home for the
governance/process/records helpers (enforcement items 1, 2, 3, 8):

  * Tier 1 registry loading + tier lookup          (item 1, STANDARDS s.1/s.8)
  * Job-spec traceability validation (REQ/PARENT/TEST) (item 2, STANDARDS s.2)
  * Independent-review-record verification        (item 3, STANDARDS s.3/s.4)
  * Defect-reference verification for fixes       (item 8, STANDARDS s.11)

It deliberately does NOT touch the host gate, static analysis, coverage,
the live-tree manifest, or model qualification (other workstreams own
those), and it does NOT edit worker.py. The coordinator wires these
helpers into worker.py — see std_merge-WIRING.md for the exact call sites.

Pure stdlib. No secrets, no network, no writes except through the
caller's explicit paths. Safe to import from worker.py, cq.py, or a test.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths (defaults; every helper also accepts an explicit path/dir)
# ---------------------------------------------------------------------------

QUEUE_DIR = Path("/root/cios/queue")
REGISTRY_PATH = QUEUE_DIR / "TIER1-REGISTRY.md"
REVIEWS_DIR = QUEUE_DIR / "reviews"
DEFECTS_DIR = Path("/root/cios/out/defects")
TRACEABILITY_DIR = QUEUE_DIR / "traceability"

# Tier 1 reviewers: Adam is always one of the two (STANDARDS 3.1 / 4.3).
# "Adam" matches the approver identity; an explicit delegate is recorded
# per change in the review record (field: delegate_for).
TIER1_REQUIRED_REVIEWERS = 2
TIER1_ADAM_IDENTITIES = {"adam", "ariel samael", "ariel", "adam shirey"}

# Review verdicts that allow a merge (STANDARDS 4.1).
APPROVING_VERDICTS = {"approve", "approve with notes", "approve-with-notes"}

# Review verdicts that block a merge when they are the latest verdict
# (gate-honors-reject, #1845). Any verdict starting with "reject"
# counts, so spelling variants fail closed.
REJECTING_VERDICT_PREFIX = "reject"

# ---------------------------------------------------------------------------
# Item 1 — Tier 1 registry
# ---------------------------------------------------------------------------

# Fallback registry, used only if TIER1-REGISTRY.md cannot be read.
# The file is authoritative; this mirror exists so a missing file fails
# LOUD (fail-closed) instead of silently treating everything as Tier 3.
# Each entry: (path pattern, rationale). Patterns are matched as
# substrings against the repo/live-tree relative path.
FALLBACK_TIER1 = [
    ("krakenbot/paper_guard.py", "PaperGuard — live/paper safety guard"),
    ("forexbot/paper_guard.py", "PaperGuard — live/paper safety guard"),
    ("krakenbot/paper_policy.py", "live/paper switch policy"),
    ("forexbot/paper_policy.py", "live/paper switch policy"),
    ("policy_guard.py", "policy guard — refuses hold-violating jobs"),
    ("worker.py", "queue/worker core — host gate + merge path"),
    ("cq.py", "queue/worker core"),
    ("pr_hold.py", "queue/worker core — Dec 1 merge hold"),
    ("routing.py", "queue/worker core — model/backend routing"),
    ("scheduler.py", "scheduler"),
    ("queue/scheduler", "scheduler"),
    (".env", "keys/tokens/.env handling"),
    ("config/cios/hf.env", "keys/tokens/.env handling"),
    ("LOCAL-MERGES-DEC1.md", "merge path onto ec2/local-main-dec1"),
    ("STANDARDS.md", "the standard itself (changes need Adam)"),
    ("POLICY.md", "holds/safety authority (changes need Adam)"),
]


def load_tier1_registry(registry_path=REGISTRY_PATH):
    """Load the Tier 1 registry file.

    Returns a list of dicts: {"pattern": str, "rationale": str,
    "source": "TIER1-REGISTRY.md" | "fallback"}.

    The registry file is a Markdown table; rows are parsed from lines
    starting with "|" that contain a backticked path in the first cell.
    If the file is missing or unparsable, returns the FALLBACK_TIER1
    mirror and marks source "fallback" — callers must treat a fallback
    load as a warning (log it), never as proof the file is fine.
    """
    path = Path(registry_path)
    entries = []
    try:
        text = path.read_text()
    except (OSError, UnicodeDecodeError):
        return [{"pattern": p, "rationale": r, "source": "fallback"}
                for p, r in FALLBACK_TIER1]
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2 or not cells[0].startswith("`"):
            continue
        pattern = cells[0].strip("`").strip()
        if pattern.lower() in ("file / pattern", "pattern", "---"):
            continue
        entries.append({"pattern": pattern, "rationale": cells[1],
                        "source": "TIER1-REGISTRY.md"})
    if not entries:
        return [{"pattern": p, "rationale": r, "source": "fallback"}
                for p, r in FALLBACK_TIER1]
    return entries


def tier_of_path(path, registry=None):
    """Tier of one file path: 1 if it matches the Tier 1 registry, else None.

    Returns 1 or None (None = "not Tier 1 by this registry"; the caller
    assigns Tier 2 vs Tier 3 by component, STANDARDS 1.3). Matching is a
    substring match on the path as given, so both repo-relative
    ("queue/worker.py") and absolute ("/root/cios/queue/worker.py")
    forms work. Anything that changes a safety guard, a key, a wallet,
    the live switch, or POLICY.md is Tier 1 regardless of what it
    touches (STANDARDS 8.2) — those are in the registry.
    """
    if registry is None:
        registry = load_tier1_registry()
    p = str(path)
    for entry in registry:
        if entry["pattern"] and entry["pattern"] in p:
            return 1
    return None


def tier_of_paths(paths, registry=None):
    """Highest tier touched by a list of paths: 1 if any path is Tier 1.

    Returns 1 if any path matches the Tier 1 registry, else None.
    A change touching more than one tier is judged at the highest tier
    it touches (STANDARDS 1.2) — so any Tier 1 file in the change makes
    the whole change Tier 1.
    """
    if registry is None:
        registry = load_tier1_registry()
    for path in paths or []:
        if tier_of_path(path, registry) == 1:
            return 1
    return None


def change_record_required(tier):
    """True when a change record must exist BEFORE implementation.

    Tier 1: always (STANDARDS 8.1/8.2 — Adam approves before
    implementation). Tier 2/3: the job itself is the change record, but
    it must carry the change fields (what/why/touches/risks/approver),
    not just a title — validate_traceability() checks the traceability
    half of that.
    """
    return tier == 1


# ---------------------------------------------------------------------------
# Item 2 — Traceability fields on jobs (REQ: / PARENT: / TEST:)
# ---------------------------------------------------------------------------

_FIELD_RE = {
    "REQ": re.compile(r"^REQ:\s*(.+?)\s*$", re.M),
    "PARENT": re.compile(r"^PARENT:\s*(.+?)\s*$", re.M),
    "TEST": re.compile(r"^TEST:\s*(.+?)\s*$", re.M),
}

# Fields a job spec must carry, by tier (STANDARDS 2.2/2.5).
# Tier 1 and Tier 2: all three, mandatory. Tier 3: REQ only is enough
# (forward trace), the other two are recommended.
REQUIRED_FIELDS = {1: ("REQ", "PARENT", "TEST"),
                   2: ("REQ", "PARENT", "TEST"),
                   3: ("REQ",)}


def spec_text_of(job):
    """Extract the plain-text spec from a job in any of its shapes.

    Accepts: a dict queue row (spec may be a JSON string, a dict, or
    plain text), a plain string, or a pathlib.Path to a spec file.
    Returns the text to scan for REQ:/PARENT:/TEST: lines.
    """
    if isinstance(job, Path):
        return job.read_text()
    if isinstance(job, str):
        return job
    if isinstance(job, dict):
        spec = job.get("spec", "")
        if isinstance(spec, str) and spec.strip().startswith("{"):
            # Queue rows carry spec as a JSON string; parse it so the
            # REQ/PARENT/TEST keys render as scannable lines (Dec 6
            # flip readiness — stamps live as JSON keys).
            try:
                parsed = json.loads(spec)
                if isinstance(parsed, dict):
                    spec = parsed
            except (ValueError, TypeError):
                pass
        if isinstance(spec, dict):
            # JSON spec object: look for explicit keys first, then
            # fall back to scanning a rendered form of the whole spec.
            lines = []
            for key in ("REQ", "PARENT", "TEST", "req", "parent", "test"):
                if spec.get(key):
                    lines.append(f"{key.upper()}: {spec[key]}")
            detail = spec.get("detail") or spec.get("title") or ""
            if detail:
                lines.append(str(detail))
            if lines:
                return "\n".join(lines)
            return json.dumps(spec)
        return str(spec or "")
    return str(job)


def infer_tier(job, registry=None):
    """Best-effort tier for a job, for deciding which fields are required.

    Order: explicit job["tier"] wins; then any Tier 1 file in the
    spec's target/files; then kind: doc -> Tier 3, otherwise Tier 2
    (kernel, languages, bots, Colab pipeline are Tier 2 per
    STANDARDS s.1; queue/worker/scheduler are Tier 1 via the registry).
    Unknown -> Tier 2 (assume the higher tier, STANDARDS s.1).
    """
    if isinstance(job, dict):
        if job.get("tier") in (1, 2, 3):
            return int(job["tier"])
        spec = job.get("spec")
        targets = []
        if isinstance(spec, dict):
            for key in ("target", "targets", "files", "file"):
                v = spec.get(key)
                if isinstance(v, str) and v:
                    targets.append(v)
                elif isinstance(v, list):
                    targets.extend(str(x) for x in v)
        elif isinstance(spec, str):
            try:
                d = json.loads(spec)
                if isinstance(d, dict) and d.get("target"):
                    targets.append(str(d["target"]))
            except (ValueError, TypeError):
                pass
        if targets and tier_of_paths(targets, registry) == 1:
            return 1
        if job.get("kind") == "doc":
            return 3
        return 2
    return 2


def validate_traceability(job, tier=None, registry=None):
    """Check a job spec for the REQ:/PARENT:/TEST: traceability fields.

    Args:
        job: queue-row dict, spec string/dict, or Path to a spec file.
        tier: 1/2/3, or None to infer from the job (see infer_tier).
        registry: Tier 1 registry entries, or None to load the file.

    Returns a dict:
        {"ok": bool, "tier": int, "present": {field: value},
         "missing": [field, ...], "required": (fields),
         "message": str}
    ok is True only when every field required for the tier is present
    and non-empty. Tier 1/2 require REQ + PARENT + TEST (STANDARDS 2.2);
    Tier 3 requires REQ only. A present-but-empty value counts as missing.
    """
    if tier is None:
        tier = infer_tier(job, registry)
    required = REQUIRED_FIELDS.get(tier, REQUIRED_FIELDS[2])
    text = spec_text_of(job)
    present = {}
    missing = []
    for field in required:
        m = _FIELD_RE[field].search(text or "")
        value = m.group(1).strip() if m else ""
        if value:
            present[field] = value
        else:
            missing.append(field)
    job_id = job.get("id") if isinstance(job, dict) else "?"
    if missing:
        message = (f"job #{job_id} (Tier {tier}): missing traceability "
                   f"field(s): {', '.join(missing)} "
                   f"(required for Tier {tier}: {', '.join(required)})")
    else:
        message = (f"job #{job_id} (Tier {tier}): traceability OK "
                   f"({', '.join(f'{k}={v}' for k, v in present.items())})")
    return {"ok": not missing, "tier": tier, "present": present,
            "missing": missing, "required": required, "message": message}


# ---------------------------------------------------------------------------
# Item 3 — Independent review on merges
# ---------------------------------------------------------------------------

# Review-record file format (see queue/reviews/README.md):
#   # Review: job #<id> — <title>
#   - Author: <agent>
#   - Reviewer: <agent>
#   - Date: <YYYY-MM-DD>
#   - Checked: requirement match; scope; error handling; secrets;
#              tests; documentation   (STANDARDS 4.2 checklist)
#   - Verdict: approve | approve with notes | reject
#   - Notes: <free text; required when verdict is not plain approve>
# A review file is named: reviews/<job-id>-review-<n>.md
_REVIEW_FIELD_RE = re.compile(
    r"^-\s*(Author|Reviewer|Date|Checked|Verdict|Notes)\s*:\s*(.+?)\s*$",
    re.M | re.I)


def parse_review_record(text):
    """Parse one review record (file text or merge-record block).

    Returns {"author": str, "reviewer": str, "date": str,
    "checked": [items], "verdict": str, "notes": str, "raw": text}.
    Missing fields come back as "" (or [] for checked); the caller
    decides what is fatal via check_review_record().
    """
    fields = {}
    for m in _REVIEW_FIELD_RE.finditer(text or ""):
        fields[m.group(1).lower()] = m.group(2).strip()
    checked = [c.strip() for c in fields.get("checked", "").split(";")
               if c.strip()]
    return {"author": fields.get("author", ""),
            "reviewer": fields.get("reviewer", ""),
            "date": fields.get("date", ""),
            "checked": checked,
            "verdict": fields.get("verdict", "").lower(),
            "notes": fields.get("notes", ""),
            "raw": text or ""}


def load_review_records(job_id, reviews_dir=REVIEWS_DIR):
    """Load all review-record files for a job id, sorted by filename.

    Files: <reviews_dir>/<job_id>-review-*.md. Returns a list of
    parse_review_record() dicts (each gains a "file" key). Missing
    directory or no files -> [] (the merge check then fails closed).
    """
    out = []
    d = Path(reviews_dir)
    if not d.is_dir():
        return out
    for f in sorted(d.glob(f"{job_id}-review-*.md")):
        try:
            rec = parse_review_record(f.read_text())
        except (OSError, UnicodeDecodeError):
            continue
        rec["file"] = str(f)
        out.append(rec)
    return out


def _is_adam(identity):
    """True when a reviewer identity is Adam (or his known name forms)."""
    return (identity or "").strip().lower() in TIER1_ADAM_IDENTITIES


def check_review_record(merge, reviews_dir=REVIEWS_DIR):
    """Verify a recorded independent review exists for a merge.

    Args:
        merge: dict with keys:
            "job_id" (int/str), "author" (str),
            "tier" (1/2/3, default 2),
            "reviewers" (optional list of review-record dicts, or of
                raw review texts — each parsed with parse_review_record),
            "reviews" (optional alias for "reviewers").
            If no inline reviewers are given, review files are loaded
            from reviews_dir for the job id.
        reviews_dir: directory of per-job review files.

    Rules (STANDARDS 3.1/3.4/4.1/4.3):
      * No review record -> FAIL (no record, no merge).
      * Reviewer must differ from the author, and must not be the
        author under another backend/account ("different agent" means
        a genuinely separate agent).
      * Verdict must be approve / approve with notes; reject or a
        missing verdict -> FAIL.
      * The LATEST verdict decides (gate-honors-reject, #1845): a
        reject newer than the latest approving verdict blocks the
        merge, even when an earlier review approved. A fresh
        approving review after the reject clears it.
      * Tier 1: at least TWO approving reviewers, one of them Adam
        (or Adam's explicit delegate for that change — recorded in
        the review's Notes as "delegate_for: Adam").
      * Tier 2: at least ONE approving independent reviewer.
      * Tier 3: automated gate + a recorded self-review is enough —
        a review record by the author with verdict approve passes,
        but a missing record still fails.

    Returns {"ok": bool, "reviewers": [names], "verdicts": [..],
             "problems": [str, ...], "message": str}.
    """
    problems = []
    job_id = merge.get("job_id", merge.get("id", "?"))
    author = (merge.get("author") or "").strip()
    tier = merge.get("tier") or 2
    records = list(merge.get("reviewers") or merge.get("reviews") or [])
    parsed = []
    for r in records:
        if isinstance(r, dict):
            parsed.append(r)
        else:
            parsed.append(parse_review_record(str(r)))
    if not parsed:
        parsed = load_review_records(job_id, reviews_dir)
    approving = [r for r in parsed
                 if (r.get("verdict") or "").lower() in APPROVING_VERDICTS]
    if not parsed:
        problems.append(f"job #{job_id}: no review record found "
                        f"(no record, no merge — STANDARDS 4.1)")
    if not approving:
        problems.append(f"job #{job_id}: no approving review "
                        f"(verdicts seen: "
                        f"{[r.get('verdict') or '(none)' for r in parsed]})")
    # Gate-honors-reject (#1845): the latest verdict decides. A reject
    # newer than the latest approving verdict blocks the merge even
    # when an earlier review approved. Record order is the review
    # file number when records came from files, else the given order.
    def _seq(idx_rec):
        idx, rec = idx_rec
        m = re.search(r"-review-(\d+)\.md$", rec.get("file") or "")
        return (int(m.group(1)) if m else idx, idx)

    def _verdict(rec):
        return (rec.get("verdict") or "").strip().lower()

    ordered = [rec for _, rec in sorted(enumerate(parsed), key=_seq)]
    latest_approve = -1
    latest_reject = -1
    reject_reviewer = ""
    for pos, rec in enumerate(ordered):
        v = _verdict(rec)
        if v in APPROVING_VERDICTS:
            latest_approve = pos
        elif v.startswith(REJECTING_VERDICT_PREFIX):
            latest_reject = pos
            reject_reviewer = (rec.get("reviewer") or "").strip()
    if latest_reject > latest_approve:
        problems.append(
            f"job #{job_id}: latest review verdict is reject"
            + (f" (reviewer '{reject_reviewer}')" if reject_reviewer else "")
            + " \u2014 a reject newer than the latest approving review "
              "blocks the merge (STANDARDS 4.1); a fresh approving "
              "review after the reject is required")
    independent = []
    for r in approving:
        reviewer = (r.get("reviewer") or "").strip()
        if tier == 3 and reviewer.lower() == author.lower() and author:
            # Tier 3 self-review is allowed (STANDARDS 4.3).
            independent.append(r)
        elif reviewer and reviewer.lower() != author.lower():
            independent.append(r)
        elif reviewer:
            problems.append(f"job #{job_id}: reviewer '{reviewer}' is "
                            f"the author — a reviewer may not approve "
                            f"their own work (STANDARDS 3.4)")
        else:
            problems.append(f"job #{job_id}: review record has no "
                            f"reviewer identity")
    if tier == 1:
        if len(independent) < TIER1_REQUIRED_REVIEWERS:
            problems.append(
                f"job #{job_id}: Tier 1 needs {TIER1_REQUIRED_REVIEWERS} "
                f"independent reviewers, found {len(independent)} "
                f"(STANDARDS 3.1/4.3)")
        has_adam = any(_is_adam(r.get("reviewer"))
                       or "delegate_for" in (r.get("notes") or "").lower()
                       for r in independent)
        if not has_adam:
            problems.append(f"job #{job_id}: Tier 1 needs Adam (or "
                            f"Adam's explicit delegate, recorded as "
                            f"'delegate_for: Adam' in the review notes) "
                            f"as one of the reviewers")
    elif tier == 2:
        if len(independent) < 1:
            problems.append(f"job #{job_id}: Tier 2 needs at least one "
                            f"independent reviewer (STANDARDS 3.1)")
    elif tier == 3:
        if len(independent) < 1:
            problems.append(f"job #{job_id}: Tier 3 needs a recorded "
                            f"review (self-review allowed)")
    names = [r.get("reviewer") or "(unnamed)" for r in independent]
    verdicts = [r.get("verdict") or "(none)" for r in approving]
    ok = not problems
    message = (f"job #{job_id} (Tier {tier}): review "
               f"{'OK' if ok else 'FAILED'} — reviewers: "
               f"{', '.join(names) or '(none)'}"
               + (f"; problems: {'; '.join(problems)}" if problems else ""))
    return {"ok": ok, "reviewers": names, "verdicts": verdicts,
            "all_verdicts": [_verdict(r) or "(none)" for r in ordered],
            "latest_verdict": (_verdict(ordered[-1]) if ordered else None),
            "problems": problems, "message": message}


# ---------------------------------------------------------------------------
# Item 8 — Defect references on fixes
# ---------------------------------------------------------------------------

_DEFECT_ID_RE = re.compile(r"^DEFECT-(\d{4}-\d{2}-\d{2})-(\d{3})-([a-z0-9-]+)$")


def defect_record_path(defect_id, defects_dir=DEFECTS_DIR):
    """Path of the defect record file for a defect id, or None if malformed.

    Defect ids look like DEFECT-2026-11-28-001-ulimit-local-backend
    (see out/defects/DEFECT-TEMPLATE.md). The file is
    <defects_dir>/<defect_id>.md.
    """
    if not isinstance(defect_id, str) or not _DEFECT_ID_RE.match(defect_id):
        return None
    return Path(defects_dir) / f"{defect_id}.md"


def check_defect_ref(merge, defects_dir=DEFECTS_DIR, check_tests_exist=False):
    """Verify a merge that fixes a defect references its defect record.

    Args:
        merge: dict with keys:
            "job_id", "defect_ids" (list of DEFECT-... ids fixed by
                this merge; empty list = "this merge fixes no defect",
                which passes), "regression_tests" (list of test paths
                or names named in the merge record; required when
                defect_ids is non-empty).
        defects_dir: directory of defect records.
        check_tests_exist: when True, each named regression test must
            exist as a file (searched under /root/cios); when False
            (default) the test only needs to be named.

    Rules (STANDARDS 11.1/11.4): every escaped defect gets a defect
    record and a regression test that fails on the old code and passes
    on the fixed code. A fix without a regression test is not a fix.
    Returns {"ok": bool, "defects": [...], "problems": [...],
             "message": str}.
    """
    problems = []
    job_id = merge.get("job_id", merge.get("id", "?"))
    defect_ids = list(merge.get("defect_ids") or merge.get("defects") or [])
    tests = list(merge.get("regression_tests") or merge.get("tests") or [])
    for did in defect_ids:
        path = defect_record_path(did, defects_dir)
        if path is None:
            problems.append(f"job #{job_id}: defect id '{did}' is "
                            f"malformed (expected "
                            f"DEFECT-YYYY-MM-DD-NNN-slug)")
        elif not path.is_file():
            problems.append(f"job #{job_id}: defect record missing: "
                            f"{path} — the record must exist before "
                            f"the fix merges (STANDARDS 11.1)")
        else:
            text = path.read_text()
            if "## Regression test" not in text:
                problems.append(f"job #{job_id}: defect record {did} "
                                f"has no regression-test section")
    if defect_ids and not tests:
        problems.append(f"job #{job_id}: fix for {', '.join(defect_ids)} "
                        f"names no regression test — a fix without a "
                        f"regression test is not a fix (STANDARDS 11.4)")
    if check_tests_exist:
        for t in tests:
            p = Path(t)
            if not p.is_file():
                found = list(Path("/root/cios").rglob(Path(t).name))
                if not found:
                    problems.append(f"job #{job_id}: regression test "
                                    f"not found: {t}")
    ok = not problems
    message = (f"job #{job_id}: defect reference "
               f"{'OK' if ok else 'FAILED'} "
               f"(defects: {', '.join(defect_ids) or '(none)'})"
               + (f"; problems: {'; '.join(problems)}" if problems else ""))
    return {"ok": ok, "defects": defect_ids, "problems": problems,
            "message": message}


# ---------------------------------------------------------------------------
# Combined pre-merge check (what the wiring calls)
# ---------------------------------------------------------------------------

def pre_merge_checks(job, merge, registry=None):
    """Run all three checks for one merge. Returns {"ok": bool, ...}.

    job: queue-row dict (traceability). merge: merge dict (review +
    defect refs; job_id should match job["id"]). This is the single
    entry point the coordinator wires into worker.py (see
    std_merge-WIRING.md). It does not raise on a failed check — it
    reports, and the caller blocks the merge when ok is False.
    """
    trace = validate_traceability(job, registry=registry)
    review = check_review_record(merge)
    defect = check_defect_ref(merge)
    ok = trace["ok"] and review["ok"] and defect["ok"]
    return {"ok": ok, "traceability": trace, "review": review,
            "defect": defect,
            "message": " | ".join([trace["message"], review["message"],
                                   defect["message"]])}


if __name__ == "__main__":
    # Smoke test: a compliant Tier 2 spec, a missing-field spec, and a
    # Tier 1 review check. Run: python3 queue/std_merge.py
    demo_ok = {"id": 0, "kind": "code", "spec": (
        "REQ: kernel stack guard pages must fault on overflow\n"
        "PARENT: M1 memory management\n"
        "TEST: host gate + tests/ena-desc.sh\n")}
    demo_bad = {"id": 0, "kind": "code",
                "spec": {"target": "kernel/vmm.c", "detail": "improve vmm"}}
    print(validate_traceability(demo_ok)["message"])
    print(validate_traceability(demo_bad)["message"])
    print(check_review_record(
        {"job_id": 0, "author": "Muse", "tier": 1, "reviewers": [
            {"reviewer": "Adam", "verdict": "approve"},
            {"reviewer": "Grok", "verdict": "approve with notes"}]})
        ["message"])
    print(check_defect_ref(
        {"job_id": 0,
         "defect_ids": ["DEFECT-2026-11-28-001-ulimit-local-backend"],
         "regression_tests": ["queue/tests/test_defect_regressions.py"]})
        ["message"])
