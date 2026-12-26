#!/usr/bin/env python3
"""Perfect-coding gate 1: pre-queue job-spec diagnostics with in-place correction.

Runs inside cq.add_job (so it covers `cq add`, the planner enqueue paths,
apply_children, seed and worker follow-ups). It checks a job spec against the
live repo tree (git ls-tree of origin/main, cached) and the jobs table:

  * kind / size / model fields are sane
  * every repo path referenced in target/detail exists, or is explicitly a
    to-be-created path (the job's own target, or text that says create/new/add)
  * python imports named in the detail resolve (stdlib, repo module, installed)
  * "job #N" references exist in the queue
  * the spec carries an Acceptance: line and an Evidence: line
  * target paths are canonical repo paths: live-host prefixes (root/, ~/,
    cios/, /root/cios/, leading /) are normalized, known live trees map to
    server/<tree>/..., and unmappable absolute/traversal targets are errors
    (job #17279; the root/cios + ~/cios + cios/ path-pollution class)

Correctable problems are FIXED IN PLACE and returned in report["corrections"]
(add_job logs them as job events). Ambiguous/unfixable problems are returned in
report["errors"]; the caller decides (cq add rejects, internal callers log).

Modes (env CIOS_SPEC_GATE): off | correct (default for internal callers) | strict.
Existing gates (syntax, doc, artifact) are untouched; this only runs earlier.
Never touches keys, .env, wallets, PaperGuard or live trading.
"""
import json, os, re, subprocess, sys, time, importlib.util
from pathlib import Path

HOME = Path.home()
REPO = Path(os.environ.get("CIOS_GATE_REPO", HOME / "cios/repo"))
TREE_CACHE = Path(os.environ.get("CIOS_GATE_TREE_CACHE", HOME / "cios/tmp/spec_gate_tree.json"))
TREE_TTL = 900
SIZES = ("S", "M", "L", "XL")
TIERS = ("tiny", "mid", "large")
KINDS = {"code", "doc", "test", "smart-contract", "build", "kbot-selfdev", "test_vectors",
         "design", "eval", "feature", "header", "ops", "parent", "port", "research",
         "toolchain", "training"}
DEFAULT_ACCEPTANCE = ("Acceptance: real logic in the target (no stubs, comment-only or scaffolding "
                      "diffs), tests that fail without the change, host gate + CI green.")
DEFAULT_EVIDENCE = "Evidence: test output and the diff showing the change."
CREATE_WORDS = re.compile(r"\b(create|creates|new|add|adds|write|writes|build|builds|introduce|scaffold|draft)\b", re.I)
PATH_RE = re.compile(r"(?<![\w./~-])((?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]*\.[A-Za-z0-9_]{1,6})(?![\w/])")
IMPORT_RE = re.compile(r"(?:^[ \t]*|`)(?:from\s+([A-Za-z_][\w.]*)\s+import\b|import\s+([A-Za-z_][\w.]*)\s*(?:$|`|,|;))", re.M)
JOBREF_RE = re.compile(r"\bjobs?\s+#(\d{1,9})\b", re.I)
SECRET_PATH_RE = re.compile(r"(^|/)(\.env[^/]*|id_rsa[^/]*|.*\.pem|.*wallet.*|.*keystore.*)$", re.I)

# --- canonical path registry (2026-12-26, job #17279) -----------------------
# Live trees under /root/cios whose repo home is server/<tree>/... (audit F1/F4).
LIVE_PREFIXES = ("queue", "bin", "security", "forexbot", "krakenbot",
                 "botlib", "scheduler", "systemd")
# Bare prefixes that are only shadow-stub trees in the repo, so a bare target
# under them means the live tree. forexbot/ and krakenbot/ are NOT here: they
# are real repo trees, so bare targets under them stay as written; only an
# explicitly live-prefixed form (/root/cios/forexbot/...) maps to server/.
SHADOW_PREFIXES = ("queue", "bin", "security", "botlib", "scheduler", "systemd")
_POLLUTED_PREFIX_RE = re.compile(
    r"^(?:/root/cios/|root/cios/|~/cios/|~[^/]*/cios/|"
    r"(?:/)?home/[^/]+/cios/|cios/|/root/|root/|~/|~[^/]*/|\./|/+)")
# Polluted or shadow-prefixed path tokens inside free-text detail. The tail
# must look like a file path (extension) so prose like "root/ cause" is safe.
_DETAIL_PATH_RE = re.compile(
    r"(?<![\w./~-])((?:/root/cios/|root/cios/|~/cios/|cios/|/root/|root/|~/|"
    r"(?:queue|bin|security|botlib|scheduler|systemd)/)"
    r"[A-Za-z0-9_./-]*\.[A-Za-z0-9_]{1,6})(?![\w/])")


def canonicalize_path(p):
    """Map a job target to its canonical repo path.

    Returns (path, error). error is None when path is usable (possibly after
    normalization); otherwise path is "" and error explains the rejection, so
    a polluted target can never land even in correct (non-strict) mode.
    """
    if not isinstance(p, str):
        return "", f"target is not a string: {p!r}"
    raw = p.strip().strip("`'\"")
    if not raw:
        return "", None
    if "://" in raw or "*" in raw or "<" in raw or " " in raw:
        return raw, None  # descriptive/glob/URL target: not this gate's class
    q = raw.replace("\\", "/")
    if q.startswith("/etc/systemd/system/"):
        q = "systemd/" + q[len("/etc/systemd/system/"):]
        polluted = True
    else:
        m = _POLLUTED_PREFIX_RE.match(q)
        polluted = bool(m)
        if m:
            q = q[m.end():]
    parts = [x for x in q.split("/") if x not in ("", ".")]
    if not parts or ".." in parts:
        return "", f"target escapes the repo or is empty after normalization: {p!r}"
    q = "/".join(parts)
    head = parts[0]
    if head == "server":
        return q, None
    if polluted:
        if head in LIVE_PREFIXES:
            return "server/" + q, None
        # e.g. root/cios/docs/x.md -> docs/x.md; but root/<unknown> with no
        # cios/ marker is an unmappable host path, not a repo path.
        if re.match(r"^(?:/root/cios/|root/cios/|~/cios/|~[^/]*/cios/|"
                    r"(?:/)?home/[^/]+/cios/|cios/|\./)", raw.replace("\\", "/")):
            return q, None
        if re.match(r"^(?:/root/|root/|~/|~[^/]*/|(?:/)?home/)", raw.replace("\\", "/")):
            pass  # host-home path outside cios/live trees: reject below
        elif raw.startswith("/") and head not in ("etc", "usr", "var", "tmp", "opt"):
            return q, None  # /docs/x.md -> docs/x.md (leading-slash typo)
        return "", (f"target {p!r} is a host path with no canonical repo mapping; "
                    f"use a repo-relative path (live trees live under server/)")
    if head in SHADOW_PREFIXES:
        return "server/" + q, None
    return q, None



class SpecRejected(ValueError):
    def __init__(self, report):
        self.report = report
        super().__init__("spec rejected: " + "; ".join(report.get("errors", [])))


def _git(*a, timeout=30):
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, timeout=timeout)


def repo_tree(force=False, repo=None):
    """Set of repo paths on origin/main (cached; no network in the hot path)."""
    global REPO
    if repo is not None:
        REPO = Path(repo)
    try:
        if not force and TREE_CACHE.exists() and time.time() - TREE_CACHE.stat().st_mtime < TREE_TTL:
            d = json.loads(TREE_CACHE.read_text())
            if d.get("repo") == str(REPO):
                return set(d["paths"])
    except Exception:
        pass
    for ref in ("origin/main", "HEAD"):
        try:
            r = _git("ls-tree", "-r", "--name-only", ref, timeout=60)
            if r.returncode == 0 and r.stdout.strip():
                paths = r.stdout.splitlines()
                try:
                    TREE_CACHE.parent.mkdir(parents=True, exist_ok=True)
                    tmp = TREE_CACHE.with_suffix(".tmp")
                    tmp.write_text(json.dumps({"repo": str(REPO), "ref": ref, "paths": paths}))
                    os.replace(tmp, TREE_CACHE)
                except Exception:
                    pass
                return set(paths)
        except Exception:
            continue
    return set()


class _Index:
    def __init__(self, tree):
        self.tree = tree
        self.roots = {p.split("/", 1)[0] for p in tree if "/" in p}
        self.dirs = set()
        self.by_base = {}
        for p in tree:
            self.by_base.setdefault(p.rsplit("/", 1)[-1], []).append(p)
            parts = p.split("/")
            for i in range(1, len(parts)):
                self.dirs.add("/".join(parts[:i]))

    def exists(self, p):
        return p in self.tree or p in self.dirs

    def resolve_unique(self, p):
        """Unambiguous real path for a wrong one: same basename, best suffix match."""
        c = self.by_base.get(p.rsplit("/", 1)[-1], [])
        if len(c) == 1:
            return c[0]
        if len(c) > 1:
            suf = [x for x in c if x.endswith("/" + p.split("/", 1)[-1]) or p.endswith("/" + x)]
            if len(suf) == 1:
                return suf[0]
        return None


def _module_resolves(mod, idx):
    top = mod.split(".")[0]
    if top in sys.stdlib_module_names:
        return True
    try:
        if importlib.util.find_spec(top) is not None:
            return True
    except Exception:
        pass
    rel = mod.replace(".", "/")
    for cand in (rel + ".py", rel + "/__init__.py"):
        if cand in idx.tree or any(p.endswith("/" + cand) for p in idx.tree):
            return True
    return (rel.rsplit("/", 1)[-1] + ".py") in idx.by_base or idx.exists(rel)


def validate_spec(*, title, size, min_model, kind, spec, jobs_conn=None, tree=None):
    """Return (fixed_fields, report). fixed_fields: dict(size,min_model,kind,spec)."""
    spec = dict(spec or {})
    errors, corrections, notes = [], [], []
    idx = _Index(tree if tree is not None else repo_tree())
    have_tree = bool(idx.tree)

    # --- field sanity
    if size not in SIZES:
        if str(size).upper() in SIZES:
            corrections.append(f"size {size!r} -> {str(size).upper()!r}"); size = str(size).upper()
        else:
            errors.append(f"invalid size {size!r}")
    if min_model not in TIERS:
        if str(min_model).lower() in TIERS:
            corrections.append(f"model {min_model!r} -> {str(min_model).lower()!r}"); min_model = str(min_model).lower()
        else:
            errors.append(f"invalid model {min_model!r}")
    target = spec.get("target") or ""
    if kind not in KINDS:
        guess = None
        if str(kind).lower() in KINDS:
            guess = str(kind).lower()
        elif not kind and target.endswith(".md"):
            guess = "doc"
        elif not kind and re.search(r"\.(py|c|h|rs|sh|sol)$", target):
            guess = "code"
        if guess:
            corrections.append(f"kind {kind!r} -> {guess!r}"); kind = guess
        else:
            errors.append(f"invalid kind {kind!r}")

    detail = spec.get("detail") or ""

    # --- canonical paths (2026-12-26, job #17279): normalize target, unit
    # targets and polluted/shadow paths in detail BEFORE any other check, so
    # duplicate detection and path checks see the canonical form. Unmappable
    # targets are errors and are cleared, never queued as written.
    if target:
        canon, err = canonicalize_path(target)
        if err:
            errors.append("target: " + err)
            corrections.append(f"target {target} -> '' (rejected host/polluted path)")
            target = ""; spec["target"] = ""
        elif canon != target:
            corrections.append(f"target {target} -> {canon} (canonical path)")
            target = canon; spec["target"] = canon
    units = spec.get("units")
    if isinstance(units, list):
        new_units = []
        for u in units:
            if isinstance(u, dict) and u.get("target"):
                canon, err = canonicalize_path(u["target"])
                if err:
                    errors.append("unit target: " + err); u = dict(u, target="")
                elif canon != u["target"]:
                    corrections.append(f"unit target {u['target']} -> {canon} (canonical path)")
                    u = dict(u, target=canon)
            new_units.append(u)
        if new_units != units:
            spec["units"] = new_units
    def _fix_detail_path(m):
        canon, err = canonicalize_path(m.group(1))
        if err or canon == m.group(1):
            return m.group(1)
        corrections.append(f"detail path {m.group(1)} -> {canon} (canonical path)")
        return canon
    detail = _DETAIL_PATH_RE.sub(_fix_detail_path, detail)
    if detail != (spec.get("detail") or ""):
        spec["detail"] = detail

    # --- rule 2 (2026-12-26): large by guess blocks with 0 attempts.
    # Cap initial min_model at mid unless spec carries explicit justification.
    if min_model == "large" and size == "S" and not (
            len(str(spec.get("large_justification") or "").strip()) >= 20
            or re.search(r"large[-_ ]justification\s*:\s*\S.{19,}", detail, re.I)):
        corrections.append("min_model large -> mid (no large_justification in spec; "
                           "add spec.large_justification to queue at large)")
        min_model = "mid"

    # --- rule 6 (2026-12-26): duplicate / already-done at queue time.
    # Target exists in tree + detail says create/write it, or a done job
    # already has same target+kind: warn + route verify-and-retire.
    if target and have_tree and idx.exists(target) and CREATE_WORDS.search(detail or title or ""):
        notes.append(f"target {target} already exists in repo: EDIT it in place, do not create it; "
                     "if content already satisfies spec, verify-and-retire instead of implementing")
        spec["edit_existing"] = True
    if jobs_conn is not None and target:
        try:
            dup = jobs_conn.execute(
                "SELECT id FROM jobs WHERE state='done' AND kind=? AND spec LIKE ? LIMIT 1",
                (kind, '%"target": "' + target + '"%')).fetchone()
            if dup:
                notes.append(f"possible duplicate: done job #{dup[0]} already targeted {target} "
                             f"({kind}); verify-and-retire if already satisfied")
                spec["possible_duplicate_of"] = int(dup[0])
        except Exception:
            pass

    # --- referenced paths (target + detail)
    def check_path(p, field, is_target, creates=False):
        if p.startswith(("~", "/")) or "://" in p or "*" in p or "<" in p:
            return None
        if SECRET_PATH_RE.search(p):
            errors.append(f"{field}: refuses secret-looking path {p}")
            return None
        if not have_tree or idx.exists(p):
            return None
        if creates and not is_target:
            notes.append(f"{p}: to-be-created (text says create/new/add near it)"); return None
        fixed = idx.resolve_unique(p)
        if fixed and not is_target:
            return fixed
        parent = p.rsplit("/", 1)[0]
        root = p.split("/", 1)[0]
        if is_target:
            notes.append(f"target {p} is a to-be-created path"); return None
        if root not in idx.roots:
            notes.append(f"{p}: unknown root, treated as to-be-created/external"); return None
        if not idx.exists(parent):
            notes.append(f"{p}: to-be-created (new directory)"); return None
        errors.append(f"{field}: path does not exist and no unambiguous match: {p}")
        return None

    if target:
        r = check_path(target, "target", True)
        if r:
            corrections.append(f"target {target} -> {r}"); spec["target"] = r
    new_detail = detail
    seen = set()
    for pm in PATH_RE.finditer(detail):
        p = pm.group(1)
        if p == target or p in seen:
            continue
        seen.add(p)
        creates = bool(CREATE_WORDS.search(detail[max(0, pm.start() - 80):pm.start()]))
        r = check_path(p, "detail", False, creates)
        if r:
            corrections.append(f"detail path {p} -> {r}")
            new_detail = re.sub(r"(?<![\w./~-])" + re.escape(p) + r"(?![\w/])", r, new_detail)

    # --- imports
    for m in IMPORT_RE.finditer(detail):
        mod = m.group(1) or m.group(2)
        if have_tree and not _module_resolves(mod, idx):
            errors.append(f"dangling import: {mod}")

    # --- job references
    if jobs_conn is not None:
        for jid in dict.fromkeys(JOBREF_RE.findall(detail)):
            try:
                if jobs_conn.execute("SELECT 1 FROM jobs WHERE id=?", (int(jid),)).fetchone() is None:
                    errors.append(f"referenced job #{jid} does not exist")
            except Exception:
                pass

    # --- acceptance / evidence (in place)
    if not re.search(r"\bacceptance\b", new_detail, re.I):
        new_detail = (new_detail.rstrip() + " " + DEFAULT_ACCEPTANCE).strip()
        corrections.append("added missing Acceptance line")
    if not re.search(r"\bevidence\b", new_detail, re.I):
        new_detail = (new_detail.rstrip() + " " + DEFAULT_EVIDENCE).strip()
        corrections.append("added missing Evidence line")
    if new_detail != detail:
        spec["detail"] = new_detail

    report = {"ok": not errors, "errors": errors, "corrections": corrections, "notes": notes,
              "tree_paths": len(idx.tree)}
    return {"size": size, "min_model": min_model, "kind": kind, "spec": spec}, report


def mode(default="correct"):
    m = os.environ.get("CIOS_SPEC_GATE", default).strip().lower()
    return m if m in ("off", "correct", "strict") else default


def diagnose_for_add(c, title, size, min_model, kind, spec, gate=None):
    """Used by cq.add_job. Returns (size,min_model,kind,spec,report|None).
    Raises SpecRejected only in strict mode. Never raises for internal gate bugs."""
    m = gate or mode()
    if mode() == "off":  # env kill switch always wins
        m = "off"
    if m == "off":
        return size, min_model, kind, spec, None
    try:
        fixed, rep = validate_spec(title=title, size=size, min_model=min_model, kind=kind,
                                   spec=spec, jobs_conn=c)
    except Exception as e:  # fail open: a broken gate must not stop job creation
        return size, min_model, kind, spec, {"ok": True, "errors": [], "corrections": [],
                                              "notes": [f"gate error ignored: {type(e).__name__}: {e}"]}
    if not rep["ok"] and m == "strict":
        raise SpecRejected(rep)
    if not rep["ok"]:  # correct mode: keep job, but record what is wrong
        spec_out = dict(fixed["spec"]); spec_out["gate1_unresolved"] = rep["errors"]
        fixed["spec"] = spec_out
    return fixed["size"], fixed["min_model"], fixed["kind"], fixed["spec"], rep


def format_report(rep):
    out = []
    for e in rep.get("errors", []): out.append("ERROR " + e)
    for e in rep.get("corrections", []): out.append("FIXED " + e)
    for e in rep.get("notes", []): out.append("note  " + e)
    return "\n".join(out)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="diagnose a job spec without queueing it")
    ap.add_argument("--title", default="x"); ap.add_argument("--size", default="S")
    ap.add_argument("--model", default="tiny"); ap.add_argument("--kind", default="doc")
    ap.add_argument("--target", default=""); ap.add_argument("--detail", default="")
    a = ap.parse_args()
    f, r = validate_spec(title=a.title, size=a.size, min_model=a.model, kind=a.kind,
                         spec={"target": a.target, "detail": a.detail})
    print(format_report(r)); sys.exit(0 if r["ok"] else 2)
