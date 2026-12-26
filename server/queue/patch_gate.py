#!/usr/bin/env python3
"""Perfect-coding gate 2: pre-PR patch diagnostics with in-place correction.

run_gate2(worktree, base) is meant to run in the worker BEFORE a job may enter
ready-for-pr. It inspects the patch (git diff base..working tree) in the job's
scratch checkout:

  * python/json/shell files parse (ast / json / bash -n)
  * imports introduced by the diff resolve
  * repo paths referenced by added string literals exist
  * no duplicate top-level function/class definitions
  * no dangling references to symbols the diff removed or renamed
  * names used as stdlib modules are imported
  * existing unit tests for touched modules pass

Correctable problems (wrong path, missing import, stale reference with one
unambiguous target, identical duplicate definition) are FIXED IN PLACE and the
whole patch is re-diagnosed until clean (max passes). Only what cannot be
corrected is returned as a failure, with the report attached. One metrics line
per job goes to gate2-metrics.jsonl (clean vs corrected-in-place vs unfixable).
Existing CI gates stay as the backstop. Never touches keys/.env/wallets/PaperGuard
or live trading files: those paths are skipped and never edited.
"""
import ast, builtins, difflib, json, os, re, subprocess, sys, time, importlib.util
from pathlib import Path

HOME = Path.home()
METRICS = Path(os.environ.get("CIOS_GATE2_METRICS", HOME / "cios/out/cios-queue/gate2-metrics.jsonl"))
SKIP_RE = re.compile(r"(^|/)(\.env[^/]*|id_rsa[^/]*|.*\.pem|.*wallet.*|.*keystore.*|.*paperguard.*|.*vault.*)$", re.I)
PATH_RE = re.compile(r"""["']((?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+\.[A-Za-z0-9]{1,6})["']""")
WRITEISH = re.compile(r"(open\([^)]*[\"'][wax]|write|mkdir|makedirs|output|\bout\b|tmp|dest|save|touch)", re.I)


def _run(cmd, cwd, timeout=120, env_extra=None):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    if env_extra: env.update(env_extra)
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, env=env)


def _pythonpath_for(tf):
    """PYTHONPATH roots implied by a test file path (job 9251): every ancestor
    dir of the test file plus the repo root, so packages like contrib/borg/borg
    resolve when pytest runs from the worktree root."""
    parts = tf.split("/")[:-1]
    roots = ["/".join(parts[:i]) for i in range(len(parts), 0, -1)] + ["."]
    old = os.environ.get("PYTHONPATH", "")
    return os.pathsep.join([r for r in roots if r] + ([old] if old else []))


def _changed(wt, base):
    r = _run(["git", "diff", "--name-only", "--diff-filter=AM", base], wt)
    files = [f for f in r.stdout.splitlines() if f and not SKIP_RE.search(f)]
    u = _run(["git", "ls-files", "--others", "--exclude-standard"], wt)
    files += [f for f in u.stdout.splitlines() if f and not SKIP_RE.search(f)]
    return sorted(dict.fromkeys(f for f in files if (Path(wt) / f).is_file() and "__pycache__" not in f and not f.endswith(".pyc")))


def _added_removed(wt, base, f):
    """(added_lines, removed_lines) for one file; whole file for untracked files."""
    r = _run(["git", "diff", "-U0", base, "--", f], wt)
    add, rem = [], []
    for ln in r.stdout.splitlines():
        if ln.startswith("+++") or ln.startswith("---"):
            continue
        if ln.startswith("+"): add.append(ln[1:])
        elif ln.startswith("-"): rem.append(ln[1:])
    if not r.stdout.strip():  # untracked or no diff text: treat as all added
        try: add = (Path(wt) / f).read_text(errors="replace").splitlines()
        except Exception: pass
    return add, rem


def _tree(wt):
    r = _run(["git", "ls-files"], wt, 60)
    return [p for p in r.stdout.splitlines() if p]


class _Repo:
    def __init__(self, wt):
        self.wt = Path(wt)
        self.files = _tree(wt)
        self.set = set(self.files)
        self.roots = {p.split("/", 1)[0] for p in self.files if "/" in p}
        self.by_base = {}
        for p in self.files:
            self.by_base.setdefault(p.rsplit("/", 1)[-1], []).append(p)

    def exists(self, p):
        return p in self.set or (self.wt / p).exists()

    def unique(self, p):
        c = self.by_base.get(p.rsplit("/", 1)[-1], [])
        return c[0] if len(c) == 1 else None

    def module_ok(self, mod, here=None):
        top = mod.split(".")[0]
        if top in sys.stdlib_module_names:
            return True
        try:
            if importlib.util.find_spec(top) is not None:
                return True
        except Exception:
            pass
        rel = mod.replace(".", "/")
        if rel + ".py" in self.set or rel + "/__init__.py" in self.set:
            return True
        # package roots implied by the importing file's location (job 9251):
        # contrib/borg/tests/test_iota.py importing borg.iota.tangle resolves
        # under root contrib/borg, mirroring the pytest PYTHONPATH fix.
        if here:
            parts = here.split("/")
            for i in range(len(parts), 0, -1):
                root = "/".join(parts[:i])
                if root + "/" + rel + ".py" in self.set or root + "/" + rel + "/__init__.py" in self.set:
                    return True
                # namespace package (no __init__.py): dir holding .py files
                if any(x.startswith(root + "/" + rel + "/") and x.endswith(".py") for x in self.set):
                    return True
        # script-style imports: sibling module in the same dir or any dir on the repo
        if here and (here + "/" + rel.split("/")[0] + ".py") in self.set:
            return True
        return any(p.endswith("/" + rel.split("/")[0] + ".py") or p == rel.split("/")[0] + ".py" for p in self.files)

    def near_module(self, mod):
        name = mod.split(".")[-1]
        names = [b[:-3] for b in self.by_base if b.endswith(".py")]
        m = difflib.get_close_matches(name, names, n=2, cutoff=0.86)
        return m[0] if len(m) == 1 else None


def _bound_names(tree):
    names = set(dir(builtins))
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): names.add(n.name)
        elif isinstance(n, ast.Import):
            for a in n.names: names.add((a.asname or a.name).split(".")[0])
        elif isinstance(n, ast.ImportFrom):
            for a in n.names: names.add(a.asname or a.name)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)): names.add(n.id)
        elif isinstance(n, ast.arg): names.add(n.arg)
        elif isinstance(n, ast.ExceptHandler) and n.name: names.add(n.name)
    return names


def _insert_import(src, mod):
    lines = src.split("\n")
    try:
        t = ast.parse(src)
    except SyntaxError:
        return src
    at = 0
    for n in t.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)) or (
                isinstance(n, ast.Expr) and isinstance(getattr(n, "value", None), ast.Constant) and isinstance(n.value.value, str)):
            at = n.end_lineno
        else:
            break
    lines.insert(at, f"import {mod}")
    return "\n".join(lines)



def _imports_module(wt, u, f):
    """True if file u imports the module defined by file f (job 9251).

    Dangling scope: a removed symbol is only dangling for files that bind
    to f's module; unrelated same-name definitions elsewhere (e.g. a test
    helper named `sign`) are not references to f's symbol."""
    mod_base = f.rsplit("/", 1)[-1][:-3]
    try:
        usrc = (Path(wt) / u).read_text(errors="replace")
    except Exception:
        return False
    try:
        t = ast.parse(usrc)
        for n in ast.walk(t):
            if isinstance(n, ast.Import):
                if any(a.name.split(".")[-1] == mod_base for a in n.names):
                    return True
            elif isinstance(n, ast.ImportFrom) and n.module:
                if n.module.split(".")[-1] == mod_base:
                    return True
                if any(a.name == mod_base for a in n.names):
                    return True
    except SyntaxError:
        pass
    return bool(re.search(r"(?:import|from)\s+[\w.]*\b" + re.escape(mod_base) + r"\b", usrc))


def _binds_symbol(wt, u, f, sym):
    """True if file u actually binds to symbol `sym` from file f (job 9251).

    Binding requires an import path to f's module: `from <f-module> import
    sym`, a bare-name use in f itself or in a file importing f's module, or
    attribute access through a module alias imported from f's module. A
    file that defines sym at top level binds to its own definition (e.g.
    identity.sign vs a removed test-local `sign`), and attribute access
    through an unrelated module does not bind either."""
    mod_base = f.rsplit("/", 1)[-1][:-3]
    try:
        usrc = (Path(wt) / u).read_text(errors="replace")
        t = ast.parse(usrc)
    except Exception:
        return False
    aliases = {}
    for n in ast.walk(t):
        if isinstance(n, ast.Import):
            for a in n.names:
                aliases[a.asname or a.name.split(".")[0]] = a.name
        elif isinstance(n, ast.ImportFrom) and n.module:
            if n.module.split(".")[-1] == mod_base and any(a.name == sym for a in n.names):
                return True
    if u != f:
        own_defs = {n.name for n in t.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        own_defs |= {tg.id for n in t.body if isinstance(n, (ast.Assign, ast.AnnAssign))
                     for tg in (n.targets if isinstance(n, ast.Assign) else [n.target])
                     if isinstance(tg, ast.Name)}
        if sym in own_defs:
            return False
    for n in ast.walk(t):
        if isinstance(n, ast.Attribute) and n.attr == sym and isinstance(n.value, ast.Name):
            mod = aliases.get(n.value.id)
            if mod and mod.split(".")[-1] == mod_base:
                return True
    if u == f or _imports_module(wt, u, f):
        return any(isinstance(n, ast.Name) and n.id == sym for n in ast.walk(t))
    return False

def _diagnose_once(wt, base, repo, fix, ctx):
    findings, fixed = [], []
    files = _changed(wt, base)
    ctx["files"] = files
    for f in files:
        p = Path(wt) / f
        try:
            src = p.read_text()
        except Exception:
            continue
        here = f.rsplit("/", 1)[0] if "/" in f else ""
        added, removed = _added_removed(wt, base, f)
        # ---- parse
        if f.endswith(".json"):
            try: json.loads(src)
            except Exception as e: findings.append({"file": f, "kind": "parse", "msg": f"json: {e}", "fixable": False})
        elif f.endswith(".sh"):
            r = _run(["bash", "-n", f], wt)
            if r.returncode: findings.append({"file": f, "kind": "parse", "msg": r.stderr.strip()[:200], "fixable": False})
        # ---- path literals (any text file with quoted repo paths)
        newsrc = src
        for ln in added:
            for m in PATH_RE.finditer(ln):
                pth = m.group(1)
                if pth.startswith(("/", "~")) or "://" in pth or "{" in pth or "%" in pth: continue
                if repo.exists(pth): continue
                if pth.split("/", 1)[0] not in repo.roots and not repo.unique(pth): continue
                if WRITEISH.search(ln): continue
                u = repo.unique(pth)
                if u:
                    if fix:
                        newsrc = newsrc.replace(f'"{pth}"', f'"{u}"').replace(f"'{pth}'", f"'{u}'")
                        fixed.append(f"{f}: path {pth} -> {u}")
                    else:
                        findings.append({"file": f, "kind": "path", "msg": f"{pth} missing; unique match {u}", "fixable": True})
                else:
                    findings.append({"file": f, "kind": "path", "msg": f"referenced path does not exist: {pth}", "fixable": False})
        if newsrc != src:
            p.write_text(newsrc); src = newsrc
        if not f.endswith(".py"):
            continue
        try:
            tree = ast.parse(src)
        except SyntaxError as e:
            findings.append({"file": f, "kind": "parse", "msg": f"py_compile: line {e.lineno}: {e.msg}", "fixable": False})
            continue
        # ---- imports introduced by the diff
        added_set = {a.strip() for a in added}
        for n in ast.walk(tree):
            mods = []
            if isinstance(n, ast.Import): mods = [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module: mods = [n.module]
            else: continue
            seg = (ast.get_source_segment(src, n) or "").strip().split("\n")[0].strip()
            if seg not in added_set: continue
            for mod in mods:
                if repo.module_ok(mod, here): continue
                near = repo.near_module(mod)
                if near and fix and "." not in mod:
                    src2 = re.sub(r"(?m)^(\s*(?:from|import)\s+)" + re.escape(mod) + r"\b", r"\g<1>" + near, src, count=1)
                    if src2 != src:
                        p.write_text(src2); src = src2
                        fixed.append(f"{f}: import {mod} -> {near}"); continue
                findings.append({"file": f, "kind": "import", "msg": f"unresolved import {mod}", "fixable": False})
        # ---- duplicate top-level defs
        seen = {}
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if n.name in seen:
                    first = seen[n.name]
                    a = "\n".join(src.split("\n")[first.lineno - 1:first.end_lineno]).strip()
                    b = "\n".join(src.split("\n")[n.lineno - 1:n.end_lineno]).strip()
                    if a == b and fix:
                        ls = src.split("\n"); del ls[n.lineno - 1:n.end_lineno]
                        src = "\n".join(ls); p.write_text(src)
                        fixed.append(f"{f}: removed identical duplicate def {n.name}")
                        return findings, fixed, True  # AST stale: re-run pass
                    findings.append({"file": f, "kind": "duplicate", "msg": f"{n.name} defined twice with different bodies", "fixable": False})
                else:
                    seen[n.name] = n
        # ---- undefined stdlib module names
        bound = _bound_names(tree)
        used = {n.value.id for n in ast.walk(tree) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
        for name in sorted(used - bound):
            if name in sys.stdlib_module_names and not name.startswith("_"):
                if fix:
                    src = _insert_import(src, name); p.write_text(src)
                    fixed.append(f"{f}: added missing import {name}")
                    return findings, fixed, True
                findings.append({"file": f, "kind": "missing-import", "msg": f"{name} used but not imported", "fixable": True})
        # ---- dangling refs to removed/renamed symbols
        # Top-level defs only (job 9251): indented methods/dunders (e.g. __init__)
        # are not module-level symbols; matching them flagged every file that
        # defines __init__ whenever a class was removed.
        rem_defs = {m.group(2) for ln in removed for m in [re.match(r"(def|class)\s+([A-Za-z_]\w*)", ln)] if m and not (m.group(2).startswith("__") and m.group(2).endswith("__"))}
        add_defs = {m.group(2) for ln in added for m in [re.match(r"(def|class)\s+([A-Za-z_]\w*)", ln)] if m}
        defined_now = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        gone = rem_defs - defined_now
        new_defs = add_defs - rem_defs
        for sym in sorted(gone):
            g = _run(["git", "grep", "-lw", "--", sym, "--", "*.py"], wt)
            # References inside other files of the same patch are updated by the
            # patch itself (and caught by import/test checks if left stale);
            # dangling guards references OUTSIDE the patch (job 9251).
            users = [u for u in g.stdout.splitlines() if u and not SKIP_RE.search(u) and (u == f or u not in files)]
            users = [u for u in users if _binds_symbol(wt, u, f, sym)]
            if not users: continue
            if len(gone) == 1 and len(new_defs) == 1 and fix:
                new = next(iter(new_defs))
                for u in users:
                    up = Path(wt) / u
                    t = up.read_text()
                    t2 = re.sub(r"\b" + re.escape(sym) + r"\b", new, t)
                    if t2 != t: up.write_text(t2)
                fixed.append(f"{f}: renamed stale references {sym} -> {new} in {', '.join(users)}")
                return findings, fixed, True
            findings.append({"file": f, "kind": "dangling", "msg": f"{sym} removed but still referenced in {', '.join(users[:5])}", "fixable": False})
    return findings, fixed, False


def _tests_for(repo, files):
    tests = []
    for f in files:
        if not f.endswith(".py"): continue
        base = f.rsplit("/", 1)[-1][:-3]
        if base.startswith("test_") or base.endswith("_test"):
            tests.append(f); continue
        # Package-root scoping (job 9251): a same-basename test in an unrelated
        # tree (e.g. server/tests/test_scheduler.py for a Borg scheduler patch)
        # is not this module's test. Accept tests in the module's own dir or in
        # a tests/ dir under any ancestor package root of the module.
        fdir = f.rsplit("/", 1)[0] if "/" in f else ""
        parts = fdir.split("/") if fdir else []
        roots = ["/".join(parts[:i]) for i in range(len(parts), 0, -1)] + [""]
        test_dirs = {fdir} | {(r + "/tests") if r else "tests" for r in roots}
        for cand in (f"test_{base}.py", f"{base}_test.py", f"test-{base}.py"):
            tests += [p for p in repo.by_base.get(cand, [])
                      if (p.rsplit("/", 1)[0] if "/" in p else "") in test_dirs]
    return sorted(dict.fromkeys(tests))



def _anti_stub(wt, base):
    """Enforced anti-stub gate (#16970/#17086), pre-PR half.

    Runs the repo checker (tools/anti_stub_gate.py, landed via PR #13639)
    against base..working-tree. No-op until the checker exists in the
    worktree (i.e. until that PR merges to main). Findings are unfixable:
    a stub diff must be rewritten, not auto-corrected.
    """
    checker = Path(wt) / "tools" / "anti_stub_gate.py"
    if not checker.is_file():
        return []
    try:
        r = _run([sys.executable, "-B", str(checker), "--repo", wt,
                  "--base", base, "--worktree"], wt, timeout=120)
    except subprocess.TimeoutExpired:
        return [{"file": "tools/anti_stub_gate.py", "kind": "anti-stub",
                 "msg": "checker timeout", "fixable": False}]
    if r.returncode == 0:
        return []
    out = (r.stdout + r.stderr).strip().splitlines()
    fails = [ln[5:] for ln in out if ln.startswith("FAIL ")] or out[-3:]
    return [{"file": ln.split(":")[0], "kind": "anti-stub", "msg": ln,
             "fixable": False} for ln in fails]

def run_gate2(worktree, base="origin/main", job_id=None, fix=True, max_passes=4, run_tests=True,
              test_timeout=300, metrics_path=None):
    wt = str(worktree)
    t0 = time.time()
    repo = _Repo(wt)
    all_fixed, findings, passes, ctx = [], [], 0, {}
    initial = None
    for passes in range(1, max_passes + 1):
        findings, fixed, again = _diagnose_once(wt, base, repo, fix, ctx)
        if initial is None:
            initial = len(findings) + len(fixed)
        all_fixed += fixed
        if again or fixed:
            repo = _Repo(wt)  # files changed: refresh and re-diagnose until clean
            if passes < max_passes:
                continue
        break
    findings += _anti_stub(wt, base)
    tests_run = []
    if run_tests and not [x for x in findings if not x["fixable"]]:
        for tf in _tests_for(repo, ctx.get("files", [])):
            try:
                r = _run([sys.executable, "-B", "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", tf], wt, test_timeout, env_extra={"PYTHONPATH": _pythonpath_for(tf)})
                tests_run.append({"test": tf, "rc": r.returncode})
                if r.returncode not in (0, 5):
                    findings.append({"file": tf, "kind": "test", "msg": (r.stdout + r.stderr).strip()[-400:], "fixable": False})
            except subprocess.TimeoutExpired:
                findings.append({"file": tf, "kind": "test", "msg": f"timeout after {test_timeout}s", "fixable": False})
    unfixable = [x for x in findings if not x["fixable"]]
    status = "unfixable" if unfixable else ("corrected" if all_fixed else "clean")
    report = {"job": job_id, "status": status, "ok": not unfixable, "passes": passes,
              "findings": findings, "corrected_in_place": all_fixed, "files": ctx.get("files", []),
              "tests": tests_run, "seconds": round(time.time() - t0, 2)}
    try:
        mp = Path(metrics_path or METRICS); mp.parent.mkdir(parents=True, exist_ok=True)
        with mp.open("a") as fh:
            fh.write(json.dumps({"ts": time.time(), "job": job_id, "status": status, "passes": passes,
                                 "initial_findings": initial, "corrected": len(all_fixed),
                                 "remaining": len(unfixable), "files": len(report["files"])}) + "\n")
    except Exception:
        pass
    return report


def format_report(rep):
    out = [f"gate2 job={rep['job']} status={rep['status']} passes={rep['passes']} files={len(rep['files'])}"]
    out += ["FIXED " + x for x in rep["corrected_in_place"]]
    out += [f"FAIL  {x['file']} [{x['kind']}] {x['msg']}" for x in rep["findings"] if not x["fixable"]]
    return "\n".join(out)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="pre-PR patch diagnostics (gate 2)")
    ap.add_argument("--worktree", required=True); ap.add_argument("--base", default="origin/main")
    ap.add_argument("--job", type=int); ap.add_argument("--no-fix", action="store_true")
    ap.add_argument("--no-tests", action="store_true")
    a = ap.parse_args()
    rep = run_gate2(a.worktree, a.base, a.job, fix=not a.no_fix, run_tests=not a.no_tests)
    print(format_report(rep)); sys.exit(0 if rep["ok"] else 2)
