#!/usr/bin/env python3
"""Enforced anti-stub gate (jobs #16970/#17086; SEAL SIEGE 0/12 ledger).

Why: 11 SEAL SIEGE jobs closed "done" via merged PRs that were 1-70 line
stubs/pseudocode (PRs #13200 #13188 #13214 #13198 #13217 #13223 #13426
#13216 #13322 #13231 #13226). CI was green because nothing rejected a stub
diff. This checker is that rejection, wired into CI (build.yml patch_gate
job) and callable pre-PR from queue gate 2 (patch_gate.run_gate2).

Modes:
  --base B --head H     judge the committed diff B..H (CI pull_request)
  --base B --worktree   judge B..working-tree incl. untracked (pre-PR)
  --files F...          audit whole files as they stand (current-main stubs)

Rules on changed implementation files (docs/tests/fixtures/workflows and
this checker + its tests are exempt; see EXEMPT):
  1. Stub markers in added lines: stub, placeholder, pseudocode,
     TODO/FIXME-implement, not implemented, example.test, decoy,
     NotImplementedError.
  2. Comment/blank-only added lines in an impl file (prose is not code).
  3. Python functions added with pass-only / ellipsis / return-constant /
     raise-NotImplemented bodies.
  4. Protected trees (contrib/seal/, contrib/dolphin/): a diff touching
     impl files there must add >= 50 substantive (non-blank, non-comment)
     impl lines AND include an accompanying test-file change. This is the
     #16970 spec rule; it is what every one of the 11 stub PRs violates.
     In --files mode a protected file must itself hold >= 50 substantive
     lines and carry no stub markers.

Exit 0 = PASS, 1 = FAIL (one FAIL line per violation), 2 = usage/git error.
Stdlib only. Defensive only; touches no firewall/ban/trading state.
"""
from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path

MIN_PROTECTED_LINES = 50
PROTECTED_PREFIXES = ("contrib/seal/", "contrib/dolphin/")
IMPL_EXTS = {".py", ".seal", ".c", ".h", ".cc", ".cpp", ".rs", ".go",
             ".js", ".ts", ".sh", ".sk", ".ai", ".ail", ".eng"}
# The checker and its tests necessarily contain the marker words; docs,
# tests, fixtures and CI config are not implementation.
EXEMPT_EXACT = {"tools/anti_stub_gate.py", "tests/test_anti_stub_gate.py"}
# server/ is a verbatim allowlisted mirror of live Contabo code synced by
# bin/cios-live-repo-sync.py (job #17277), not a generated patch: stub
# markers / pass-only bodies there are live reality, judged by the sync
# secret gate + manifest, not by this generated-patch gate.
EXEMPT_PREFIXES = (".github/", "docs/", "server/")
MARKER_RE = re.compile(
    r"(?i)(\bstub\b|\bplaceholder\b|\bpseudocode\b|"
    r"\b(?:todo|fixme)\b[^\n]*\bimplement|not[ _-]?implemented|"
    r"example\.test|\bdecoy\b|NotImplementedError)")
COMMENT_RE = re.compile(r"^\s*(#|//|/\*|\*|--|;)")


def is_test(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    return ("/tests/" in f"/{path}" or name.startswith("test_")
            or name.endswith(("_test.py", "_test.c", ".test")))


def is_impl(path: str) -> bool:
    if path in EXEMPT_EXACT or path.startswith(EXEMPT_PREFIXES):
        return False
    if is_test(path) or "/fixtures/" in f"/{path}":
        return False
    return Path(path).suffix in IMPL_EXTS


def is_protected(path: str) -> bool:
    return path.startswith(PROTECTED_PREFIXES) and is_impl(path)


def substantive(lines) -> int:
    return sum(1 for ln in lines if ln.strip() and not COMMENT_RE.match(ln))


def git(repo: str, *args: str) -> str:
    r = subprocess.run(["git", "-C", repo, *args],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()[:300]}")
    return r.stdout


def parse_diff(diff: str) -> dict:
    """path -> list of (new_lineno, added_text)."""
    out, path, lineno = {}, None, 0
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            path = line[6:]
            out.setdefault(path, [])
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            lineno = int(m.group(1)) if m else 0
        elif path is not None and line.startswith("+") and not line.startswith("+++"):
            out[path].append((lineno, line[1:]))
            lineno += 1
        elif path is not None and not line.startswith("-"):
            lineno += 1
    return {p: v for p, v in out.items() if v}


def collect_diff(repo, base, head, worktree):
    if worktree:
        added = parse_diff(git(repo, "diff", "-U0", base))
        for f in git(repo, "ls-files", "--others",
                     "--exclude-standard").splitlines():
            p = Path(repo) / f
            if p.is_file():
                added[f] = [(i + 1, ln) for i, ln in
                            enumerate(p.read_text(errors="replace").splitlines())]
        return added
    return parse_diff(git(repo, "diff", "-U0", f"{base}..{head}"))


def head_text(repo, head, worktree, path):
    if worktree:
        p = Path(repo) / path
        return p.read_text(errors="replace") if p.is_file() else None
    r = subprocess.run(["git", "-C", repo, "show", f"{head}:{path}"],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def python_body_violations(path, src, added_linenos):
    """Added Python functions whose body cannot do any work."""
    bad = []
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return [f"{path}: python does not parse ({e.msg} line {e.lineno})"]
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.lineno not in added_linenos:
            continue
        body = [n for n in node.body
                if not (isinstance(n, ast.Expr)
                        and isinstance(n.value, ast.Constant)
                        and isinstance(n.value.value, str))]
        if not body:
            bad.append(f"{path}:{node.lineno} {node.name}() docstring-only body")
        elif all(isinstance(n, ast.Pass) for n in body):
            bad.append(f"{path}:{node.lineno} {node.name}() pass-only body")
        elif len(body) == 1 and isinstance(body[0], ast.Expr) \
                and isinstance(body[0].value, ast.Constant) \
                and body[0].value.value is Ellipsis:
            bad.append(f"{path}:{node.lineno} {node.name}() ellipsis-only body")
        elif len(body) == 1 and isinstance(body[0], ast.Return) \
                and isinstance(body[0].value, ast.Constant):
            bad.append(f"{path}:{node.lineno} {node.name}() return-constant body")
        elif len(body) == 1 and isinstance(body[0], ast.Raise):
            bad.append(f"{path}:{node.lineno} {node.name}() raise-only body")
    return bad


def judge_diff(repo, base, head, worktree):
    added = collect_diff(repo, base, head, worktree)
    fails, impl_files = [], 0
    protected_added, test_changed = 0, False
    for path, lines in sorted(added.items()):
        if is_test(path):
            test_changed = True
        if not is_impl(path):
            continue
        impl_files += 1
        texts = [t for _, t in lines]
        for lineno, text in lines:
            m = MARKER_RE.search(text)
            if m:
                fails.append(f"{path}:{lineno} stub marker {m.group(0)!r}: "
                             f"{text.strip()[:80]}")
        if substantive(texts) == 0:
            fails.append(f"{path}: comment/blank-only change "
                         f"({len(texts)} added lines, 0 substantive)")
        if is_protected(path):
            protected_added += substantive(texts)
        if path.endswith(".py"):
            src = head_text(repo, head, worktree, path)
            if src is not None:
                fails += python_body_violations(
                    path, src, {n for n, _ in lines})
    protected_touched = [p for p in added if is_protected(p)]
    if protected_touched:
        if protected_added < MIN_PROTECTED_LINES:
            fails.append(
                f"protected impl {protected_touched}: only "
                f"{protected_added} substantive added lines "
                f"(< {MIN_PROTECTED_LINES} required)")
        if not test_changed:
            fails.append(
                f"protected impl {protected_touched}: no accompanying "
                f"test-file change in diff")
    return fails, impl_files


def judge_files(paths):
    fails = []
    for path in paths:
        text = Path(path).read_text(errors="replace")
        lines = text.splitlines()
        for i, ln in enumerate(lines, 1):
            m = MARKER_RE.search(ln)
            if m:
                fails.append(f"{path}:{i} stub marker {m.group(0)!r}: "
                             f"{ln.strip()[:80]}")
        if is_protected(path) and substantive(lines) < MIN_PROTECTED_LINES:
            fails.append(f"{path}: protected file holds only "
                         f"{substantive(lines)} substantive lines "
                         f"(< {MIN_PROTECTED_LINES} required)")
    return fails


def main(argv=None):
    ap = argparse.ArgumentParser(description="enforced anti-stub gate")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--worktree", action="store_true")
    ap.add_argument("--files", nargs="+")
    a = ap.parse_args(argv)
    try:
        if a.files:
            fails, scope = judge_files(a.files), f"{len(a.files)} files"
        elif a.base:
            fails, n = judge_diff(a.repo, a.base, a.head, a.worktree)
            scope = f"{n} impl files in diff"
        else:
            ap.error("need --base or --files")
    except RuntimeError as e:
        print(f"anti_stub_gate ERROR: {e}")
        return 2
    for f in fails:
        print(f"FAIL {f}")
    if fails:
        print(f"anti_stub_gate: FAIL ({len(fails)} violations, {scope})")
        return 1
    print(f"anti_stub_gate: PASS ({scope})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
