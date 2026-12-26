#!/usr/bin/env python3
"""Allowlisted one-way live -> repo server/ sync with secret-scan gate.

Job #17277 (audit 2026-12-26 F1/F3/F9): the repo did not contain the
running system. This syncs ONLY an explicit allowlist of live code/config
into the repo `server/` tree via a scratch clone (hooks disabled, repo
code never executed), secret-scans every candidate file before it is
copied, and opens (optionally CI-waits and squash-merges) a PR.

Hard rules:
- Denylist by name pattern: *.env, *secret*, *key*, *token*, credentials,
  state/, logs, caches, *.bak*, queue.db, data files, wallet/key material.
- Any secret-pattern hit in file content: file excluded, name reported,
  value NEVER printed, logged, or committed.
- Drift count + manifest written to /root/cios/state/live-repo-sync.json.
- GitHub token read from queue/config.ini [github] token_file (same as
  worker.py); only ever sent as an Authorization header.
"""
import argparse, configparser, fcntl, hashlib, json, os, re, shutil
import subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path

LIVE = Path("/root/cios")
STATE = LIVE / "state" / "live-repo-sync.json"
ALERT_LOG = LIVE / "state" / "live-repo-sync-alert.log"
CLONE = LIVE / "state" / "live-sync-clone"
LOCK = LIVE / "state" / "live-repo-sync.lock"
BRANCH = "cios/live-repo-sync"
MAX_BYTES = 2_000_000

CODE_EXT = {".py", ".sh", ".pl", ".rb", ".js", ".mjs", ".ts", ".c", ".h",
            ".md", ".nft", ".conf", ".ini", ".toml", ".yaml", ".yml",
            ".seal", ".rules", ".j2", ".tmpl", ".template", ".service",
            ".timer", ".socket", ".path"}
# (live source, repo dest under server/, recursive, allowed exts or None=code rule)
TREES = [
    (LIVE / "queue", "queue", False, {".py"}),
    (LIVE / "bin", "bin", False, None),
    (LIVE / "security", "security", True, None),
    (LIVE / "forexbot", "forexbot", False, {".py"}),
    (LIVE / "krakenbot" / "krakenbot", "krakenbot", True, None),
    (LIVE / "botlib", "botlib", True, None),
]
MANAGED = ["queue", "bin", "security", "forexbot", "krakenbot", "botlib",
           "scheduler", "systemd"]

DENY_NAME = re.compile(
    r"(?i)(secret|credential|passwd|password|private[_-]?key|api[_-]?key|"
    r"token|wallet|key|\.env($|\.)|\.key$|\.pem$|\.p12$|\.pfx$|id_rsa|"
    r"id_ed25519|\.bak|~$|\.swp$|\.swo$|\.pyc$|\.pyo$|__pycache__|"
    r"queue\.db|\.db$|\.sqlite|\.log$|\.csv$|\.jsonl$|\.json$|\.gz$|"
    r"\.zip$|\.tar$|\.enc$|\.lock$|\.pid$|\.out$|\.tmp$)")
DENY_DIR = {"state", "logs", "log", "cache", "caches", "__pycache__",
            ".pytest_cache", ".git", "node_modules", "out", "data",
            "backups", "tmp", "runs", "work"}

SECRET_PATTERNS = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("sk-key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("aws-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google-key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("hf-token", re.compile(r"\bhf_[A-Za-z0-9]{20,}\b")),
    ("gitlab-token", re.compile(r"\bglpat-[A-Za-z0-9_-]{15,}\b")),
    ("telegram-token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b")),
    ("bearer", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._-]{25,}")),
    ("url-credentials", re.compile(r"https?://[^/\s:@'\"]+:[^/\s@'\"]{4,}@")),
    ("assignment", re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|secret[_-]?key|"
        r"client[_-]?secret|password|passwd|private[_-]?key|oanda[_-]?token|"
        r"kraken[_-]?secret)\b\s*[:=]\s*['\"]([^'\"]{8,})['\"]")),
]
PLACEHOLDER = re.compile(
    r"(?i)(example|placeholder|changeme|change-me|your[-_]|xxx+|<[^>]+>|"
    r"\$\{|os\.environ|getenv|none|null|test|fake|dummy|sample|redacted|"
    r"\.\.\.|^\*+$|^0+$)")


def secret_hit(text):
    """Return pattern name of first hit, or None. Never returns values."""
    for name, pat in SECRET_PATTERNS:
        for m in pat.finditer(text):
            if re.search(r"(?i)(EXAMPLE|changeme|placeholder)", m.group(0)):
                continue
            if name == "assignment" and PLACEHOLDER.search(m.group(1)):
                continue
            if name == "private-key":
                # A bare header inside a redaction regex / test string is
                # not a key. Require an actual base64 key body after it.
                body = text[m.end():m.end() + 2000]
                if not re.search(r"(?m)^[A-Za-z0-9+/=]{40,}\s*$", body):
                    continue
            return name
    return None


def is_code_file(p: Path, exts):
    if exts is not None:
        return p.suffix in exts
    if p.suffix in CODE_EXT:
        return True
    if p.suffix == "" :  # extensionless: executable or shebang script
        try:
            if os.access(p, os.X_OK):
                return True
            with p.open("rb") as f:
                return f.read(2) == b"#!"
        except OSError:
            return False
    return False


def collect():
    """Return (included, excluded) where included=[(src, repo_rel)],
    excluded=[(name, reason)] names/reasons only."""
    included, excluded = [], []

    def consider(src: Path, rel: str, exts):
        name = src.name
        if any(part in DENY_DIR for part in Path(rel).parts[:-1]):
            excluded.append((rel, "denied-dir")); return
        if DENY_NAME.search(name):
            excluded.append((rel, "denied-name")); return
        if not is_code_file(src, exts):
            excluded.append((rel, "not-code")); return
        try:
            size = src.stat().st_size
            if size > MAX_BYTES:
                excluded.append((rel, "too-large")); return
            data = src.read_bytes()
        except OSError:
            excluded.append((rel, "unreadable")); return
        if b"\x00" in data:
            excluded.append((rel, "binary")); return
        text = data.decode("utf-8", errors="replace")
        hit = secret_hit(text)
        if hit:
            excluded.append((rel, f"secret-pattern:{hit}")); return
        included.append((src, rel, hashlib.sha256(data).hexdigest(), data))

    for src_dir, dest, recursive, exts in TREES:
        if not src_dir.is_dir():
            excluded.append((dest + "/", "missing-live-dir")); continue
        if recursive:
            for root, dirs, files in os.walk(src_dir):
                dirs[:] = sorted(d for d in dirs if d not in DENY_DIR
                                 and not DENY_NAME.search(d))
                for fn in sorted(files):
                    p = Path(root) / fn
                    rel = f"{dest}/{p.relative_to(src_dir).as_posix()}"
                    if p.is_symlink():
                        excluded.append((rel, "symlink")); continue
                    consider(p, rel, exts)
        else:
            for p in sorted(src_dir.iterdir()):
                if p.is_dir():
                    continue
                rel = f"{dest}/{p.name}"
                if p.is_symlink():
                    excluded.append((rel, "symlink")); continue
                consider(p, rel, exts)
    # scheduler: schedule.ini only
    sched = LIVE / "scheduler" / "schedule.ini"
    if sched.is_file():
        consider(sched, "scheduler/schedule.ini", {".ini"})
    # systemd units + drop-ins
    unit_dir = Path("/etc/systemd/system")
    for p in sorted(unit_dir.glob("cios*.service")) + \
             sorted(unit_dir.glob("cios*.timer")):
        if p.is_symlink():
            excluded.append((f"systemd/{p.name}", "symlink")); continue
        consider(p, f"systemd/{p.name}", {".service", ".timer"})
    for d in sorted(unit_dir.glob("cios*.service.d")) + \
             sorted(unit_dir.glob("cios*.timer.d")):
        if d.is_dir():
            for p in sorted(d.iterdir()):
                if p.is_file() and not p.is_symlink():
                    consider(p, f"systemd/{d.name}/{p.name}", {".conf"})
    return included, excluded


def managed_shape(rel):
    """True if a repo server/ path is in the sync-managed shape (so
    deletion propagates). Repo-only tests/examples/nested dirs inside
    managed trees are preserved."""
    parts = rel.split("/")
    if len(parts) < 2:
        return False
    tree, rest = parts[0], parts[1:]
    if tree == "queue":
        return len(rest) == 1 and rest[0].endswith(".py")
    if tree == "bin":
        return len(rest) == 1
    if tree == "forexbot":
        return len(rest) == 1 and rest[0].endswith(".py")
    if tree == "scheduler":
        return rest == ["schedule.ini"]
    if tree in ("security", "krakenbot", "botlib", "systemd"):
        return True
    return False


def syntax_check(included):
    bad = []
    for src, rel, _, data in included:
        if rel.endswith(".py"):
            try:
                compile(data, rel, "exec")
            except SyntaxError:
                bad.append(rel)
    return bad


def sh(cmd, cwd=None, timeout=600, check=True):
    env = dict(os.environ, HOME="/root", GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True,
                       timeout=timeout, env=env)
    if check and r.returncode:
        raise RuntimeError(f"{cmd[:4]} rc={r.returncode}: "
                           f"{(r.stdout + r.stderr)[-600:]}")
    return r


def git(*a, check=True, timeout=600):
    return sh(["git", "-c", "core.hooksPath=/dev/null", "-C", str(CLONE), *a],
              check=check, timeout=timeout)


def gh_cfg():
    cfg = configparser.ConfigParser()
    cfg.read(LIVE / "queue" / "config.ini")
    return cfg["github"]


def gh(method, path, body=None):
    g = gh_cfg()
    token = Path(os.path.expanduser(g["token_file"])).read_text().strip()
    url = f"https://api.github.com/repos/{g['owner']}/{g['repo']}{path}"
    req = urllib.request.Request(
        url, method=method,
        data=json.dumps(body).encode() if body is not None else None)
    req.add_header("Authorization", "Bearer " + token)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def ensure_clone():
    if not (CLONE / ".git").is_dir():
        CLONE.parent.mkdir(parents=True, exist_ok=True)
        ref = LIVE / "repo"
        cmd = ["git", "-c", "core.hooksPath=/dev/null", "clone",
               "--no-checkout"]
        if (ref / ".git").exists():
            cmd += ["--reference", str(ref), "--dissociate"]
        cmd += ["https://github.com/ariel3samael57-sonofjerry/CIOS.git",
                str(CLONE)]
        sh(cmd, timeout=1200)
    for attempt in range(3):
        r = git("fetch", "--prune", "origin", "main", timeout=900,
                check=False)
        if r.returncode == 0:
            break
        time.sleep(20)
    else:
        raise RuntimeError(f"git fetch failed: {(r.stdout + r.stderr)[-400:]}")


def write_state(state):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")
    tmp.replace(STATE)


def alert(msg):
    with ALERT_LOG.open("a") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}\n")


def ci_status(sha):
    code, data = gh("GET", f"/actions/runs?head_sha={sha}&per_page=100")
    if code != 200:
        return "unreadable", f"actions/runs HTTP {code}"
    runs = data.get("workflow_runs") or []
    if not runs:
        return "pending", "no Actions runs yet"
    summ = ", ".join(f"{r.get('name')}={r.get('conclusion') or r.get('status')}"
                     for r in runs)
    if any((r.get("status") or "") != "completed" for r in runs):
        return "pending", summ
    ok = {"success", "skipped", "neutral"}
    if all((r.get("conclusion") or "") in ok for r in runs) and \
       any(r.get("conclusion") == "success" for r in runs):
        return "green", summ
    return "red", summ


def run_sync(wait_merge=False, dry_run=False):
    included, excluded = collect()
    bad_syntax = syntax_check(included)
    secret_excluded = [n for n, r in excluded if r.startswith("secret-pattern")]
    state = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "job": 17277, "included": len(included),
        "excluded_count": len(excluded),
        "excluded": [{"name": n, "reason": r} for n, r in sorted(excluded)],
        "secret_excluded_names": sorted(secret_excluded),
        "syntax_errors": bad_syntax, "drift": None, "pr": None,
        "merge_sha": None, "status": "collecting",
    }
    if secret_excluded:
        alert(f"secret-gate excluded {len(secret_excluded)} file(s): "
              + ", ".join(sorted(secret_excluded)))
    if dry_run:
        state["status"] = "dry-run"
        write_state(state)
        print(json.dumps({k: state[k] for k in
              ("included", "excluded_count", "secret_excluded_names",
               "syntax_errors", "status")}, indent=2))
        return state

    ensure_clone()
    git("checkout", "-f", "-B", BRANCH, "origin/main")
    git("clean", "-fdx", "--", "server")
    server = CLONE / "server"
    # drift: live allowlist hashes vs origin/main server/ tree
    live_hashes = {rel: h for _, rel, h, _ in included}
    repo_hashes = {}
    for dest in MANAGED:
        d = server / dest
        if d.is_dir():
            for p in d.rglob("*"):
                if p.is_file():
                    rel = p.relative_to(server).as_posix()
                    if managed_shape(rel):
                        repo_hashes[rel] = \
                            hashlib.sha256(p.read_bytes()).hexdigest()
    drift = sum(1 for rel, h in live_hashes.items()
                if repo_hashes.get(rel) != h) + \
            sum(1 for rel in repo_hashes if rel not in live_hashes)
    state["drift"] = drift

    # Delete only managed-shape repo files; preserve repo-only unmanaged
    # paths inside managed trees (e.g. server/queue/tests/,
    # server/queue/config.ini.example, server/bin/<subdir>/).
    for rel in repo_hashes:
        if rel not in live_hashes:
            (server / rel).unlink(missing_ok=True)
    for dest in MANAGED:
        d = server / dest
        if d.is_dir():
            for root, dirs, files in os.walk(d, topdown=False):
                if not os.listdir(root):
                    os.rmdir(root)
    for src, rel, _, data in included:
        dst = server / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)  # exact bytes that passed the secret gate
        if os.access(src, os.X_OK):
            dst.chmod(0o755)
    manifest = {
        "job": 17277,
        "source": "allowlisted live trees on Contabo -> server/",
        "files": {rel: live_hashes[rel] for rel in sorted(live_hashes)},
        "excluded": [{"name": n, "reason": r} for n, r in sorted(excluded)],
    }
    (server / "SYNC-MANIFEST.json").write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    git("add", "-A", "--", "server")
    staged = git("diff", "--cached", "--name-only").stdout.strip()
    if not staged:
        state["status"] = "in-sync"
        write_state(state)
        print(f"in-sync drift={drift} included={len(included)}")
        return state
    changed = len(staged.splitlines())
    state["changed_files"] = changed
    git("-c", "user.name=cios-live-sync",
        "-c", "user.email=ariel3samael57@gmail.com",
        "commit", "-q", "-m",
        f"server: allowlisted live->repo sync (job #17277, drift {drift})",
        "-m", f"{len(included)} files synced, {len(excluded)} excluded by "
              f"allowlist/secret gate (names in server/SYNC-MANIFEST.json). "
              f"No secret values committed.")
    sha = git("rev-parse", "HEAD").stdout.strip()
    git("push", "-f", "origin", f"HEAD:refs/heads/{BRANCH}", timeout=900)
    # open PR if none open for this head
    g = gh_cfg()
    code, pulls = gh("GET", f"/pulls?state=open&head={g['owner']}:{BRANCH}")
    pr = pulls[0] if code == 200 and pulls else None
    if pr is None:
        body = (f"Allowlisted live->`server/` sync (job #17277, audit "
                f"2026-12-26 F1/F3/F9).\n\n- files synced: {len(included)}\n"
                f"- drift vs main before sync: {drift}\n"
                f"- excluded by allowlist/secret gate: {len(excluded)} "
                f"(names+reasons in `server/SYNC-MANIFEST.json`; secret "
                f"values never committed)\n"
                f"- secret-pattern exclusions: {len(secret_excluded)}\n"
                f"- syntax errors in live .py (mirrored as-is): "
                f"{bad_syntax or 'none'}\n")
        code, pr = gh("POST", "/pulls", {
            "title": "[queue #17277] server: allowlisted live->repo sync",
            "head": BRANCH, "base": "main", "body": body})
        if code not in (200, 201):
            state.update(status="pr-create-failed", pr_http=code)
            write_state(state); alert(f"PR create failed HTTP {code}")
            raise RuntimeError(f"PR create HTTP {code}")
    num = pr["number"]
    state.update(pr=num, pr_url=pr.get("html_url"), head_sha=sha,
                 status="pr-open")
    write_state(state)
    print(f"PR #{num} {pr.get('html_url')} drift={drift} "
          f"included={len(included)} excluded={len(excluded)} "
          f"changed={changed}")
    if not wait_merge:
        return state
    deadline = time.time() + 30 * 60
    time.sleep(30)
    while True:
        st, summ = ci_status(sha)
        print(f"CI {st}: {summ}", flush=True)
        if st in ("green", "red", "unreadable") or time.time() > deadline:
            break
        time.sleep(60)
    state["ci"] = st; state["ci_summary"] = summ
    if st != "green":
        state["status"] = f"ci-{st}-pr-left-open"
        write_state(state); alert(f"PR #{num} CI {st}; left open")
        return state
    code, res = gh("PUT", f"/pulls/{num}/merge",
                   {"merge_method": "squash", "sha": sha})
    if code != 200:
        state.update(status="merge-failed", merge_http=code)
        write_state(state); alert(f"PR #{num} merge failed HTTP {code}")
        raise RuntimeError(f"merge HTTP {code}: {str(res)[:200]}")
    state.update(status="merged", merge_sha=res.get("sha"))
    gh("DELETE", f"/git/refs/heads/{BRANCH}")
    git("fetch", "origin", "main", timeout=900)
    # verify merged main hashes match live sample (all files)
    git("checkout", "-f", "origin/main")
    mism = []
    for rel, h in sorted(live_hashes.items()):
        p = server / rel
        if not p.is_file() or \
           hashlib.sha256(p.read_bytes()).hexdigest() != h:
            mism.append(rel)
    state["verify_mismatches"] = mism
    state["verify_checked"] = len(live_hashes)
    if mism:
        state["status"] = "merged-verify-mismatch"
        alert(f"merged PR #{num} but {len(mism)} hash mismatches")
    write_state(state)
    print(f"merged PR #{num} sha={res.get('sha')} "
          f"verified={len(live_hashes)} mismatches={len(mism)}")
    return state


def self_test():
    assert secret_hit('api_key = "' + "abcd1234efgh5678" + '"') == "assignment"
    assert secret_hit('password = "example-password"') is None
    assert secret_hit("x = os.environ['API_KEY']") is None
    hdr = "-----BEGIN " + "PRIVATE KEY-----"
    assert secret_hit(hdr + "\n" + "A" * 64 + "\n") == "private-key"
    assert secret_hit("redact " + hdr + " pattern") is None
    assert secret_hit("token = read_token_file()") is None
    assert DENY_NAME.search("cios-admin.env")
    assert DENY_NAME.search("my-token.txt")
    assert DENY_NAME.search("worker.py.bak-20261226")
    assert not DENY_NAME.search("worker.py")
    print("self-test OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--wait-ci-merge", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test(); sys.exit(0)
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    with LOCK.open("w") as lf:
        try:
            fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("another sync running; exiting"); sys.exit(0)
        os.nice(10)
        run_sync(wait_merge=a.wait_ci_merge, dry_run=a.dry_run)
