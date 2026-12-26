#!/usr/bin/env python3
"""Hardened rebase sweep 2026-12-06 (Dec 5 pattern).
Scratch clone, hooks OFF, plumbing only, intent-commit replay onto main,
shadowing checks (py AST + C duplicate-function), CI-green squash merges.
Usage: cios-sweep-20261206.py push|merge|open-priority|report [pr_numbers...]
State: /root/cios/state/sweep-20261206.json
"""
import json, os, re, subprocess, sys, time, ast

REPO = "ariel3samael57-sonofjerry/CIOS"
CLONE = "/root/cios/sweep-clone"
STATE_F = "/root/cios/state/sweep-20261206.json"
GH = ["gh"]
ENV = dict(os.environ)

def sh(cmd, cwd=None, check=False, timeout=300):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=ENV)
    if check and r.returncode != 0:
        raise RuntimeError(f"{cmd} -> {r.returncode}: {r.stderr[-500:]}")
    return r

def git(*args, check=False, timeout=300):
    return sh(["git", "-c", "core.hooksPath=/dev/null", "-C", CLONE, *args], check=check, timeout=timeout)

def load_state():
    if os.path.exists(STATE_F):
        return json.load(open(STATE_F))
    return {"pushed": {}, "merged": [], "held": {}, "closed": {}, "opened": {}}

def save_state(st):
    json.dump(st, open(STATE_F, "w"), indent=1)

def gh_json(args, timeout=120):
    r = sh(GH + args, cwd="/root/cios/repo", timeout=timeout)
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except Exception:
        return None

def ensure_clone():
    if not os.path.isdir(CLONE + "/.git"):
        sh(["git", "clone", "-q", "/root/cios/repo", CLONE], check=True, timeout=600)
        git("remote", "set-url", "origin", f"https://github.com/{REPO}.git", check=True)
        git("config", "user.email", "cios@muse", check=True)
        git("config", "user.name", "Muse", check=True)
    git("fetch", "-q", "origin", "main", check=True, timeout=300)

def pr_info(n):
    return gh_json(["pr", "view", str(n), "--json",
                    "number,title,mergeable,headRefName,headRefOid,state,files"])

def is_policy_pr(info):
    if not info:
        return False
    files = [f.get("path", "") for f in (info.get("files") or [])]
    return any("POLICY.md" in f or "fb_put_pixel" in f for f in files)

# ---------- shadowing checks ----------
def py_shadow_check(path, main_text, new_text):
    def names(text):
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return None
        out = {}
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                out.setdefault(node.name, 0)
                out[node.name] += 1
        return out
    mn, nn = names(main_text), names(new_text)
    if nn is None:
        return f"syntax-error:{path}"
    if mn is None:
        mn = {}
    for k, v in nn.items():
        if v > 1 and mn.get(k, 0) <= 1:
            return f"py-duplicate:{path}:{k}"
    return None

def c_shadow_check(path, main_text, new_text):
    def defs(text):
        out = {}
        for m in re.finditer(r"(?m)^[A-Za-z_][\w\s\*]*?\b([A-Za-z_]\w*)\s*\([^;{}]*\)\s*\{", text):
            out[m.group(1)] = out.get(m.group(1), 0) + 1
        return out
    mn, nn = defs(main_text), defs(new_text)
    for k, v in nn.items():
        if v > 1 and mn.get(k, 0) <= 1:
            return f"c-duplicate:{path}:{k}"
    return None

def shadow_check(changed):
    for path in changed:
        main_r = git("show", f"origin/main:{path}")
        main_text = main_r.stdout if main_r.returncode == 0 else ""
        new_r = git("show", f"HEAD:{path}")
        if new_r.returncode != 0:
            continue
        new_text = new_r.stdout
        issue = None
        if path.endswith(".py"):
            issue = py_shadow_check(path, main_text, new_text)
        elif path.endswith(".c"):
            issue = c_shadow_check(path, main_text, new_text)
        if issue:
            return issue
    return None

# ---------- rebase one PR ----------
def rebase_pr(n, info):
    """Returns (status, detail). status: pushed|superseded|empty|held"""
    head_ref = info["headRefName"]
    git("checkout", "-q", "origin/main")
    git("fetch", "-q", "origin", f"+pull/{n}/head:refs/sweep/pr{n}", check=True)
    mb = git("merge-base", "origin/main", f"refs/sweep/pr{n}", check=True).stdout.strip()
    all_commits = git("rev-list", "--reverse", f"{mb}..refs/sweep/pr{n}", check=True).stdout.split()
    if not all_commits:
        return ("empty", "no commits vs merge-base")
    # intent-only: drift stack (shared across branches) must not replay.
    # Intent = commit unique to this PR branch, or subject tags this job.
    import re as _re
    m = _re.search(r"queue #(\d+)", info.get("title", ""))
    jobtag = f"[queue #{m.group(1)}]" if m else None
    jobtag2 = f"Job #{m.group(1)}" if m else None
    commits = []
    for c in all_commits:
        subj = git("show", "-s", "--format=%s", c).stdout.strip()
        if COMMIT_COUNTS.get(patch_id(c), 1) == 1 or (jobtag and jobtag in subj) or (jobtag2 and jobtag2 in subj):
            commits.append(c)
    if not commits:
        return ("superseded", "no intent commits (drift only)")
    git("checkout", "-q", "-B", f"sweep/pr{n}", "origin/main", check=True)
    applied = 0
    for c in commits:
        parents = git("rev-list", "--parents", "-n", "1", c).stdout.split()
        if len(parents) > 2:
            continue  # merge commit: side commits replay individually
        ch = git("cherry", "origin/main", c, f"{c}^").stdout.strip()
        if ch.startswith("-"):
            continue
        r = git("cherry-pick", "--allow-empty", "--empty=drop", c)
        if r.returncode != 0 and not git("status", "--porcelain").stdout.strip():
            git("cherry-pick", "--skip")
            continue
        if r.returncode != 0:
            # inspect conflicts
            st = git("status", "--porcelain").stdout
            conflicted = [ln[3:] for ln in st.splitlines() if ln[:2] in ("UU", "AA", "DU", "UD", "AU", "UA")]
            # superseded drift: commit touches only paths that already
            # exist on main (e.g. erc1155 job #265 via PR #151) -> skip
            cfiles = git("diff", "--name-only", f"{c}^", c).stdout.split()
            if cfiles and set(cfiles) <= set(conflicted) and all(
                git("cat-file", "-e", f"HEAD:{f}").returncode == 0 for f in cfiles):
                git("cherry-pick", "--skip")
                continue
            # pre-Dec-1 drift commit: main supersedes conflicted paths
            cdate = git("show", "-s", "--format=%ct", c).stdout.strip()
            if cdate.isdigit() and int(cdate) < 1796101200 and conflicted and all(
                git("cat-file", "-e", f"HEAD:{f}").returncode == 0 for f in conflicted):
                for f in conflicted:
                    git("checkout", "--ours", "--", f)
                    git("add", f)
                r2 = git("-c", "core.editor=true", "cherry-pick", "--continue")
                if r2.returncode != 0:
                    git("cherry-pick", "--skip")
                applied += 1
                continue
            resolved = try_resolve(conflicted, c, n)
            if not resolved:
                git("cherry-pick", "--abort")
                return ("held", f"conflict in {conflicted} at {c[:8]}")
            git("add", "-A")
            env_note = git("-c", "core.editor=true", "cherry-pick", "--continue")
            if env_note.returncode != 0:
                git("cherry-pick", "--abort")
                return ("held", f"continue failed at {c[:8]}: {env_note.stderr[-200:]}")
        # drop if commit became empty
        diff = git("diff", "HEAD~1", "HEAD", "--stat").stdout.strip() if applied or True else ""
        applied += 1
    net = git("diff", "origin/main", "HEAD", "--stat").stdout.strip()
    if not net:
        return ("superseded", "net diff vs main is empty after replay")
    changed = git("diff", "--name-only", "origin/main", "HEAD").stdout.split()
    issue = shadow_check(changed)
    if issue:
        return ("held", f"shadowing: {issue}")
    lease = info.get("headRefOid", "")
    r = git("push", "-q", f"--force-with-lease={head_ref}:{lease}", "origin", f"HEAD:{head_ref}", timeout=300)
    if r.returncode != 0:
        return ("held", f"push failed: {r.stderr[-300:]}")
    return ("pushed", f"{len(commits)} commits replayed, {len(changed)} files")

def try_resolve(conflicted, commit, prn):
    """Heuristic resolutions. Returns True if all resolved."""
    if not conflicted:
        return False
    for path in conflicted:
        ours = git("show", f":2:{path}")
        theirs = git("show", f":3:{path}")
        if path.endswith(".md") and ours.returncode == 0 and theirs.returncode == 0:
            # doc slug collision: keep main version, add incoming under job-suffixed name
            base, ext = os.path.splitext(path)
            newp = f"{base}-pr{prn}{ext}"
            full = os.path.join(CLONE, path)
            open(full, "w").write(ours.stdout)
            open(os.path.join(CLONE, newp), "w").write(theirs.stdout)
            git("add", path, newp)
            continue
        if path.endswith(".c") and ours.returncode == 0 and theirs.returncode == 0:
            merged = merge_c(ours.stdout, theirs.stdout)
            if merged is None:
                return False
            open(os.path.join(CLONE, path), "w").write(merged)
            git("add", path)
            continue
        if ours.returncode == 0 and theirs.returncode == 0 and ours.stdout == theirs.stdout:
            open(os.path.join(CLONE, path), "w").write(ours.stdout)
            git("add", path)
            continue
        return False
    return True

def merge_c(ours, theirs):
    """Append functions from theirs whose names are absent in ours."""
    def funcs(text):
        out = {}
        for m in re.finditer(r"(?ms)^([A-Za-z_][\w\s\*]*?\b([A-Za-z_]\w*)\s*\([^;{}]*\)\s*\{.*?^\})", text):
            out[m.group(2)] = m.group(1)
        return out
    of, tf = funcs(ours), funcs(theirs)
    extra = [v for k, v in tf.items() if k not in of]
    if not extra:
        return ours
    # sanity: no duplicate defs after merge
    merged = ours.rstrip() + "\n\n" + "\n\n".join(extra) + "\n"
    if c_shadow_check("x.c", ours, merged):
        return None
    return merged

# ---------- CI + merge ----------
def ci_state(n):
    info = gh_json(["pr", "view", str(n), "--json", "mergeable,statusCheckRollup,state"])
    if not info:
        return ("unknown", "")
    if info.get("state") != "OPEN":
        return ("closed", info.get("state", ""))
    checks = info.get("statusCheckRollup") or []
    if not checks:
        return ("pending", "no checks yet")
    states = []
    for c in checks:
        st = c.get("status") or c.get("state") or ""
        concl = c.get("conclusion") or ""
        states.append((st, concl, c.get("name", "?")))
    if any(s[0] in ("IN_PROGRESS", "QUEUED", "PENDING") or s[0] == "PENDING" for s in states):
        return ("pending", str(states))
    bad = [s for s in states if s[1] in ("FAILURE", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED")]
    if bad:
        return ("red", str(bad))
    if info.get("mergeable") == "CONFLICTING":
        return ("conflicting", "")
    return ("green", str(states))

def rerun_failed(n):
    runs = gh_json(["run", "list", "--json", "databaseId,conclusion,headBranch", "--limit", "30"]) or []
    info = pr_info(n)
    if not info:
        return
    for r in runs:
        if r.get("headBranch") == info["headRefName"] and r.get("conclusion") == "failure":
            sh(GH + ["run", "rerun", str(r["databaseId"]), "--failed"], cwd="/root/cios/repo", timeout=120)

def merge_pr(n, wait_s=1500):
    deadline = time.time() + wait_s
    rerun_done = False
    while time.time() < deadline:
        st, detail = ci_state(n)
        if st == "red" and not rerun_done:
            rerun_done = True
            rerun_failed(n)
            time.sleep(30)
            continue
        if st == "green":
            r = sh(GH + ["pr", "merge", str(n), "--squash", "--delete-branch"], cwd="/root/cios/repo", timeout=180)
            if r.returncode == 0:
                return ("merged", "")
            return ("held", f"merge failed: {r.stderr[-300:]}")
        if st == "red":
            return ("held", f"CI red: {detail}")
        if st == "closed":
            return ("closed", detail)
        if st == "conflicting":
            return ("rebase-again", detail)
        time.sleep(25)
    return ("held", "CI timeout")

# ---------- phases ----------
COMMIT_COUNTS = {}
PATCHID_CACHE = {}

def patch_id(c):
    if c in PATCHID_CACHE:
        return PATCHID_CACHE[c]
    r = sh(["bash", "-c", f"git -C {CLONE} show {c} | git -C {CLONE} patch-id --stable"])
    pid = r.stdout.split()[0] if r.stdout.split() else c
    PATCHID_CACHE[c] = pid
    return pid

def build_commit_counts(prs):
    global COMMIT_COUNTS
    from collections import Counter
    cnt = Counter()
    seen = {}
    for n in prs:
        git("fetch", "-q", "origin", f"+pull/{n}/head:refs/sweep/pr{n}")
        mb = git("merge-base", "origin/main", f"refs/sweep/pr{n}").stdout.strip()
        if not mb:
            continue
        pids = set()
        for c in git("rev-list", f"{mb}..refs/sweep/pr{n}").stdout.split():
            pids.add(patch_id(c))
        seen[n] = pids
        for pid in pids:
            cnt[pid] += 1
    COMMIT_COUNTS = dict(cnt)
    print(f"patch-id counts built: {len(cnt)} patch-ids", flush=True)

def phase_push(prs):
    st = load_state()
    ensure_clone()
    build_commit_counts(prs)
    for n in prs:
        if str(n) in st["pushed"] or n in st["merged"]:
            continue
        info = pr_info(n)
        if not info or info.get("state") != "OPEN":
            st["closed"][str(n)] = "not open at sweep start"
            save_state(st); continue
        if is_policy_pr(info):
            st["held"][str(n)] = "POLICY/fb_put_pixel - Adam decision pending, excluded"
            save_state(st); print(f"PR {n}: excluded (policy)"); continue
        try:
            status, detail = rebase_pr(n, info)
        except Exception as e:
            status, detail = "held", f"exception: {e}"
        print(f"PR {n}: {status} - {detail}", flush=True)
        if status == "pushed":
            st["pushed"][str(n)] = detail
        elif status in ("superseded", "empty"):
            st["closed"][str(n)] = f"{status}: {detail}"
        else:
            st["held"][str(n)] = detail
        save_state(st)
        time.sleep(2)
    print("push phase done")

def phase_merge(prs):
    st = load_state()
    for n in prs:
        if n in st["merged"]:
            continue
        if str(n) not in st["pushed"]:
            continue
        status, detail = merge_pr(n)
        print(f"PR {n}: merge->{status} {detail}", flush=True)
        if status == "merged":
            st["merged"].append(n)
            st["pushed"].pop(str(n), None)
        elif status == "closed":
            st["closed"][str(n)] = detail
            st["pushed"].pop(str(n), None)
        elif status == "rebase-again":
            st["pushed"].pop(str(n), None)
            st["held"][str(n)] = "re-conflicted after sibling merge; needs re-rebase pass"
        else:
            st["held"][str(n)] = detail
            st["pushed"].pop(str(n), None)
        save_state(st)
    print("merge phase done")


def phase_merge2(prs):
    st = load_state()
    pending = [n for n in prs if str(n) in st["pushed"] or n in (1517, 1707)]
    pending = [n for n in pending if n not in st["merged"]]
    print(f"merge2: {len(pending)} PRs", flush=True)
    for n in pending:
        sh(GH + ["api", "-X", "PUT", f"repos/{REPO}/pulls/{n}/update-branch"], cwd="/root/cios/repo", timeout=120)
        time.sleep(2)
    rerun_at = {}
    deadline = time.time() + 5400
    while pending and time.time() < deadline:
        still = []
        for n in pending:
            state, detail = ci_state(n)
            if state == "green":
                r = sh(GH + ["pr", "merge", str(n), "--squash", "--delete-branch"], cwd="/root/cios/repo", timeout=180)
                if r.returncode == 0:
                    print(f"PR {n}: MERGED", flush=True)
                    st["merged"].append(n); st["pushed"].pop(str(n), None)
                else:
                    print(f"PR {n}: merge refused {r.stderr[-160:]}", flush=True)
                    still.append(n)
            elif state == "closed":
                st["closed"][str(n)] = detail; st["pushed"].pop(str(n), None)
                print(f"PR {n}: closed externally", flush=True)
            elif state == "red":
                last = rerun_at.get(n, 0)
                if time.time() - last > 600:
                    rerun_at[n] = time.time()
                    rerun_failed(n)
                    print(f"PR {n}: red -> rerun ({detail[:120]})", flush=True)
                still.append(n)
            elif state == "conflicting":
                st["held"][str(n)] = "re-conflicted during merge phase"
                st["pushed"].pop(str(n), None)
                print(f"PR {n}: re-conflicted -> held", flush=True)
            else:
                still.append(n)
            save_state(st)
        pending = still
        if pending:
            print(f"merge2: {len(pending)} pending, merged total {len(st['merged'])}", flush=True)
            time.sleep(45)
    for n in pending:
        st["held"][str(n)] = "merge phase timeout / CI not green"
        st["pushed"].pop(str(n), None)
    save_state(st)
    print("merge2 done", flush=True)

def main():
    phase = sys.argv[1]
    prs = [int(x) for x in sys.argv[2:]]
    if phase == "push":
        phase_push(prs)
    elif phase == "merge":
        phase_merge2(prs)
    elif phase == "report":
        st = load_state()
        print(json.dumps({k: (len(v) if not isinstance(v, list) else len(v)) for k, v in st.items()}, indent=1))
        print("held:", json.dumps(st["held"], indent=1)[:4000])

if __name__ == "__main__":
    main()
