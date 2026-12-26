#!/usr/bin/env python3
"""Additive per-job git workspace for CIOS queue workers.

work/CIOS is a shallow clone, and every job starts by checking out `main`,
so `git worktree add` is not safe (one branch cannot be checked out in two
worktrees). Each job instead gets its own `git clone --local` under
/root/cios/queue/work/job-<id> (hardlinks on the same filesystem). The
reference tree work/CIOS is never used as a running job's cwd.

Disk guard: do not create a job clone if / is above DISK_MAX_PCT used or
free space is below DISK_MIN_FREE_GB, or if the work/ tree itself exceeds
WORK_MAX_MB after pruning stale job-* dirs. The shared reference tree
work/CIOS (the persistent base repo, ~1.5 GB) is excluded from that
measurement (Adam's decision 2026-11-29, same pattern as the load-guard
work-dir exclusion): it is not per-job clutter, and counting it against
the cap left no headroom for a job clone.

Ownership: each setup() takes an exclusive flock on work/.lock-job-<id>
and holds it until cleanup() in the same process. A second worker for the
same id must not rmtree or clone over a live workdir (this was the overnight
rc=128 / 'cannot change to work/job-N' failure when mesh and priority-cycle
both launched the same job). cleanup() removes the dir only if this process
holds that lock.

Commit retention: a job clone's unique commits live only in that clone
until they are fetched into the persistent base repo (REFERENCE, usually
work/CIOS). cleanup() and prune_stale() MUST persist every non-default
local branch (e.g. ec2/q-<id>-...) into REFERENCE and verify
`git rev-parse --verify refs/heads/<branch>` there BEFORE deleting the
job dir. If persist cannot be verified, the workdir is left in place so
the commit cannot vanish. This is required under the Dec 1 push hold
(and any other local-only commit mode): queue.db may record
`local commit <sha>` on a named branch, and that ref must remain
reachable after teardown.

This module does not import or edit worker.py or cq.py.
"""
from __future__ import annotations

import fcntl
import os
import shutil
import subprocess
import time
from pathlib import Path

CIOS = Path(os.environ.get("CIOS", "/root/cios"))
Q = CIOS / "queue"
WORK_ROOT = Q / "work"
REFERENCE = WORK_ROOT / "CIOS"
DISK_MAX_PCT = 85
DISK_MIN_FREE_GB = 4.0
WORK_MAX_MB = 2500
CLONE_HEADROOM_MB = 400  # conservative extra per new checkout
STALE_UNLOCKED_SEC = 60  # prune leftover dirs only after the creating process has had a chance to lock

# jid -> open lock file object held by this process
_LOCKS: dict[int, object] = {}


def log(msg: str) -> None:
    ts = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    print(f"{ts} job-worktree: {msg}", flush=True)


def _sh(cmd, cwd=None, timeout=180) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=timeout)


_du_cache = {}
def _du_mb_cached(path) -> int:
    # 60s cache + exclusive-lock single-flight (2026-12-20 scan fix):
    # uncached du per lane per job was a stampede. Losers use stale/0.
    import json as _json
    key = str(path)
    cache = Path("/root/cios/state/du-cache-" + re.sub(r"[^A-Za-z0-9]", "_", key)[-60:] + ".json")
    try:
        d = _json.loads(cache.read_text())
        if time.time() - float(d["ts"]) < 60:
            return int(d["mb"])
        stale = int(d["mb"])
    except Exception:
        stale = 0
    try:
        cache.parent.mkdir(parents=True, exist_ok=True)
        lf = open(str(cache) + ".lock", "w")
        try:
            fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            lf.close(); return stale
        try:
            r = _sh(["du", "-sm", key])
            mb = int((r.stdout or "0").split()[0])
        except Exception:
            mb = stale
        try:
            cache.write_text(_json.dumps({"ts": time.time(), "mb": mb}))
        except Exception:
            pass
        lf.close()
        return mb
    except Exception:
        return stale

import re

def disk_status() -> dict:
    u = shutil.disk_usage("/")
    used_pct = (u.used / u.total) * 100 if u.total else 0
    free_gb = u.free / (1024 ** 3)
    work_mb = 0
    reference_mb = 0
    if WORK_ROOT.is_dir():
        # apparent size is fine for a guard; hardlinked clones look bigger with du -sb
        work_mb = _du_mb_cached(WORK_ROOT)
    if REFERENCE.is_dir():
        # The shared reference tree (work/CIOS, the persistent base repo) is
        # NOT per-job clutter: exclude it from the isolate-guard measurement
        # (Adam's decision 2026-11-29). Fail safe to 0 on du error, so the
        # guard falls back to counting everything (strict) rather than
        # wrongly passing. du counts each hardlinked inode once per run, and
        # the job clones are hardlinks to the reference objects, so the
        # shared inodes cancel in the subtraction: the result is the
        # per-job footprint, not the reference tree.
        reference_mb = _du_mb_cached(REFERENCE)
    work_mb_excl_ref = max(0, work_mb - reference_mb)
    return {
        "used_pct": used_pct,
        "free_gb": free_gb,
        "work_mb": work_mb,
        "reference_mb": reference_mb,
        "work_mb_excl_ref": work_mb_excl_ref,
    }


def disk_guard(reason: str = "clone") -> None:
    st = disk_status()
    if st["used_pct"] > DISK_MAX_PCT:
        raise RuntimeError(
            f"disk guard: / is {st['used_pct']:.0f}% used (> {DISK_MAX_PCT}%); skipping {reason}"
        )
    if st["free_gb"] < DISK_MIN_FREE_GB:
        raise RuntimeError(
            f"disk guard: {st['free_gb']:.1f} GB free < {DISK_MIN_FREE_GB} GB; skipping {reason}"
        )
    if st["reference_mb"] == 0 and REFERENCE.is_dir():
        # du measurement failed/lock-contended (2026-12-22 #7207: ref
        # read 0, total 2194 counted against cap -> false disk guard).
        # Real disk guards above (85% / 4GB free) still bind; do not
        # false-block lanes on a measurement failure.
        log(f"disk guard: reference du unavailable, skipping work-cap check {st}")
    elif st["work_mb_excl_ref"] + CLONE_HEADROOM_MB > WORK_MAX_MB:
        raise RuntimeError(
            f"disk guard: work/ is {st['work_mb_excl_ref']} MB excl. shared work/CIOS "
            f"({st['reference_mb']} MB; total {st['work_mb']} MB), headroom {CLONE_HEADROOM_MB} MB "
            f"would exceed {WORK_MAX_MB} MB; skipping {reason}"
        )


def job_dir(jid: int) -> Path:
    return WORK_ROOT / f"job-{int(jid)}"


def lock_path(jid: int) -> Path:
    return WORK_ROOT / f".lock-job-{int(jid)}"


def live_job_ids() -> set[int]:
    ids: set[int] = set()
    r = _sh(["pgrep", "-af", "worker.py|cios-job-worker"])
    for ln in (r.stdout or "").splitlines():
        if "pgrep" in ln:
            continue
        parts = ln.split()
        if "--job" in parts:
            try:
                ids.add(int(parts[parts.index("--job") + 1]))
            except (ValueError, IndexError):
                pass
    return ids


def _acquire(jid: int, blocking: bool = False):
    """Open and flock work/.lock-job-<id>. Returns the file object, or None if busy."""
    jid = int(jid)
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    lf = open(lock_path(jid), "a+")
    try:
        flags = fcntl.LOCK_EX
        if not blocking:
            flags |= fcntl.LOCK_NB
        fcntl.flock(lf, flags)
    except BlockingIOError:
        lf.close()
        return None
    except Exception:
        lf.close()
        raise
    try:
        lf.seek(0)
        lf.truncate()
        lf.write(f"{os.getpid()}\n")
        lf.flush()
    except Exception:
        pass
    return lf


def _release(jid: int, lf, remove_file: bool = True) -> None:
    if lf is None:
        return
    try:
        fcntl.flock(lf, fcntl.LOCK_UN)
    except Exception:
        pass
    try:
        lf.close()
    except Exception:
        pass
    if remove_file:
        try:
            lock_path(int(jid)).unlink(missing_ok=True)
        except Exception:
            pass


def _is_locked_by_other(jid: int) -> bool:
    """True if another process currently holds the exclusive lock."""
    if int(jid) in _LOCKS:
        return False
    lp = lock_path(jid)
    if not lp.exists():
        return False
    try:
        with open(lp, "a+") as lf:
            try:
                fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
            try:
                fcntl.flock(lf, fcntl.LOCK_UN)
            except Exception:
                pass
    except OSError:
        return False
    return False


def _is_git_worktree(path: Path) -> bool:
    if not path.is_dir():
        return False
    # Broken/incomplete clone (no own HEAD): git -C would walk up and
    # discover the PARENT repo, making prune persist parent branches
    # from a non-repo path (~50s fetch failure x27 dirs on every setup,
    # 2026-12-22 lane stall). Require this dir's own git metadata.
    gd = path / ".git"
    if not (gd.is_file() or (gd / "HEAD").exists()):
        return False
    r = _sh(["git", "-C", str(path), "rev-parse", "--is-inside-work-tree"], timeout=30)
    return r.returncode == 0 and "true" in (r.stdout or "").lower()


def _rmtree_safe(path: Path) -> None:
    """Remove a directory tree without raising IsADirectoryError on the path itself."""
    if not path.exists() and not path.is_symlink():
        return
    if path.is_symlink() or path.is_file():
        try:
            path.unlink()
        except IsADirectoryError:
            shutil.rmtree(path, ignore_errors=True)
        except FileNotFoundError:
            return
        return
    if path.is_dir():
        shutil.rmtree(path, ignore_errors=True)
        if path.exists():
            time.sleep(0.05)
            shutil.rmtree(path, ignore_errors=True)


def _clone_into(dest: Path) -> None:
    if not (REFERENCE / ".git").exists() and not (REFERENCE / "HEAD").exists():
        raise RuntimeError(f"reference tree missing: {REFERENCE}")
    # Shallow + checkout of `main` in every job => worktrees are unsafe.
    # --local uses hardlinks on the same filesystem; fallback to a plain copy clone.
    # REFERENCE is shallow, so --local is ignored and a full clone copies
    # every pack/ref (5,916 packs / 19k refs, 51s solo, >180s under lane
    # concurrency -> 2026-12-22 stall). Workers only need main (they fetch
    # origin main --depth 20 next), so clone single-branch first (~10s).
    # Clone source: CIOS/repo (full, 18 packs, ~3s) not REFERENCE
    # (shallow, 5,916 packs/19k refs; upload-pack pack search made even
    # single-branch clones exceed 180s under lane load, 2026-12-22).
    # Worker fetches origin main --depth 20 next; persist still REFERENCE.
    _src = CIOS / "repo"
    if not (_src / ".git").exists():
        _src = REFERENCE
    # Fail fast: NEVER fall back to full REFERENCE clone (5,916 packs /
    # 19k refs, >180s under load). One single-branch retry only.
    r = None
    for _attempt in range(2):
        try:
            r = _sh(["git", "clone", "--single-branch", "--branch", "main", "--no-tags",
                     "--no-checkout", str(_src), str(dest)], timeout=180)
        except Exception as e:
            log(f"clone attempt {_attempt+1} timed out/failed: {e}")
            r = None
        if r is not None and r.returncode == 0:
            break
        if dest.exists():
            _rmtree_safe(dest)
    if r is None or r.returncode != 0:
        raise RuntimeError(f"git clone failed: {((r.stderr or r.stdout or '') if r else 'timeout')[-500:]}")
    if not dest.is_dir():
        raise RuntimeError(f"git clone did not create workdir {dest}")
    # Materialize a checkout so worker.py can fetch/reset immediately.
    # Detached HEAD is fine; the worker checks out main then the job branch.
    head = _sh(["git", "-C", str(dest), "rev-parse", "HEAD"], timeout=30)
    if head.returncode != 0:
        co = _sh(["git", "-C", str(dest), "checkout", "--detach", "HEAD"], timeout=120)
        if co.returncode != 0:
            log(f"checkout --detach HEAD in {dest.name}: {(co.stderr or '')[-300:]}")
    else:
        co = _sh(["git", "-C", str(dest), "checkout", "-f", "HEAD"], timeout=120)
        if co.returncode != 0:
            log(f"checkout HEAD in {dest.name}: {(co.stderr or '')[-300:]}")
    if not _is_git_worktree(dest):
        raise RuntimeError(
            f"['git', '-C', {str(dest)!r}] rc=128: clone is not a usable worktree: "
            f"{(head.stderr or '')[-200:]}"
        )
    # A --local clone's origin points at REFERENCE (a local path), so a
    # worker `git push origin` lands in REFERENCE, never GitHub, and the
    # PR-create POST then fails 422 "head invalid" (2026-12-01 stall:
    # #703/#910/#956). Repoint origin at REFERENCE's own origin (GitHub)
    # so pushes from job clones reach GitHub. Auth is global (credential
    # helper), so clones authenticate the same way REFERENCE does.
    # persist_job_refs fetches by path and is unaffected.
    _url = _git(REFERENCE, "remote", "get-url", "origin", timeout=30)
    _gh_url = (_url.stdout or "").strip()
    if _gh_url:
        _su = _git(dest, "remote", "set-url", "origin", _gh_url, timeout=30)
        if _su.returncode != 0:
            log(f"clone {dest.name}: origin repoint to GitHub failed: "
                f"{(_su.stderr or '')[-200:]}")
    else:
        log(f"clone {dest.name}: REFERENCE has no origin URL; "
            "origin left pointing at REFERENCE (pushes will not reach GitHub)")



PROTECTED_BRANCHES = frozenset({"main", "master"})


def _git(repo: Path, *args: str, timeout: int = 180) -> subprocess.CompletedProcess:
    return _sh(["git", "-C", str(repo), *args], timeout=timeout)


def _same_repo(a: Path, b: Path) -> bool:
    try:
        return a.resolve() == b.resolve()
    except OSError:
        return False


def _branch_sha(repo: Path, branch: str) -> str:
    r = _git(repo, "rev-parse", "--verify", f"refs/heads/{branch}", timeout=30)
    if r.returncode != 0:
        return ""
    return (r.stdout or "").strip()


def list_local_branches(repo: Path) -> list[str]:
    r = _git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads", timeout=60)
    if r.returncode != 0:
        return []
    return [ln.strip() for ln in (r.stdout or "").splitlines() if ln.strip()]


def _unique_dest_name(dest: Path, branch: str, sha: str) -> str:
    """Choose a dest branch name that does not clobber a different commit."""
    existing = _branch_sha(dest, branch)
    if not existing or existing == sha:
        return branch
    short = sha[:7] or "unknown"
    alt = f"{branch}-retained-{short}"
    # Keep names reasonable if the original was already truncated.
    if len(alt) > 120:
        alt = f"{branch[:80]}-retained-{short}"
    existing_alt = _branch_sha(dest, alt)
    if not existing_alt or existing_alt == sha:
        return alt
    return f"{alt}-{sha[:12]}"


def persist_job_refs(src: Path, dest: Path | None = None) -> list[str]:
    """Copy unique local branches from a job clone into the persistent base repo.

    Returns the list of branch names verified in dest. Raises RuntimeError if a
    unique job branch cannot be verified in dest; the caller must not delete src.
    Default branches (main/master) are never updated on dest.
    """
    dest = dest or REFERENCE
    if not src or not Path(src).exists():
        return []
    src = Path(src)
    dest = Path(dest)
    if not _is_git_worktree(src):
        return []
    if not ((dest / ".git").exists() or (dest / "HEAD").exists()):
        raise RuntimeError(f"persistent repo missing: {dest}")

    branches = [b for b in list_local_branches(src) if b not in PROTECTED_BRANCHES]
    # Detached HEAD with a unique commit not already on a listed branch.
    head = _git(src, "rev-parse", "HEAD", timeout=30)
    head_sha = (head.stdout or "").strip() if head.returncode == 0 else ""
    head_ref = _git(src, "symbolic-ref", "-q", "HEAD", timeout=30)
    detached = head_ref.returncode != 0
    if detached and head_sha:
        already = False
        for b in branches:
            if _branch_sha(src, b) == head_sha:
                already = True
                break
        if not already:
            # Reuse job-<id> from the directory name when possible.
            name = src.name if src.name.startswith("job-") else f"job-{src.name}"
            branches.append(f"{name}-HEAD-{head_sha[:7]}")
            # Create the named ref in src so fetch has a heads ref to copy.
            tmp_branch = branches[-1]
            if tmp_branch not in list_local_branches(src):
                cr = _git(src, "branch", tmp_branch, head_sha, timeout=30)
                if cr.returncode != 0:
                    raise RuntimeError(
                        f"could not name detached HEAD {head_sha[:12]} in {src}: "
                        f"{(cr.stderr or cr.stdout or '')[-300:]}"
                    )

    if not branches:
        return []

    # Same repo: just verify the refs already exist.
    if _same_repo(src, dest):
        missing = [b for b in branches if b not in PROTECTED_BRANCHES and not _branch_sha(dest, b)]
        if missing:
            raise RuntimeError(f"persistent repo is the job dir but missing branches: {missing}")
        return [b for b in branches if _branch_sha(dest, b)]

    persisted: list[str] = []
    errors: list[str] = []
    for branch in branches:
        if branch in PROTECTED_BRANCHES:
            continue
        # For a synthetic detached-HEAD name, the src ref is that name;
        # for normal branches the src ref is the original branch.
        src_ref = branch
        src_sha = _branch_sha(src, src_ref)
        if not src_sha:
            # Should not happen; skip rather than fail a typo of a synthetic name
            # that failed to create? Fail closed.
            errors.append(f"{branch}: missing in job clone")
            continue
        dest_name = _unique_dest_name(dest, branch, src_sha)
        existing = _branch_sha(dest, dest_name)
        if existing == src_sha:
            persisted.append(dest_name)
            continue
        # Fetch + verify with retries: under concurrent REFERENCE ref
        # activity a fetch can transfer the objects yet leave the ref
        # unverified (2026-12-02 #901: objects landed, rev-parse verify
        # read missing). The fetch is idempotent, so retry before
        # failing the job; also accept if a concurrent persist landed
        # the same sha meanwhile.
        got = ""
        fetch_err = ""
        for attempt in range(3):
            r = _git(
                dest,
                "fetch",
                "--no-tags",
                "--force",
                str(src),
                f"+refs/heads/{src_ref}:refs/heads/{dest_name}",
                timeout=180,
            )
            if r.returncode != 0:
                fetch_err = (r.stderr or r.stdout or "")[-300:]
                got = _branch_sha(dest, dest_name)
                if got == src_sha:
                    fetch_err = ""
                    break
                if attempt < 2:
                    time.sleep(0.5)
                continue
            fetch_err = ""
            got = _branch_sha(dest, dest_name)
            if got == src_sha:
                break
            if attempt < 2:
                log(f"persist {dest_name}: verify read {got or 'missing'} "
                    f"after fetch (attempt {attempt + 1}/3); retrying")
                time.sleep(0.5)
        if fetch_err:
            errors.append(
                f"{branch}->{dest_name}: fetch failed: {fetch_err}"
            )
            continue
        if got != src_sha:
            # Dangling-object fallback (#2588): the fetch may have landed
            # the commit object without the ref verifying (concurrent ref
            # activity, checked-out branch, packed-refs races). If the
            # object is in dest, name it directly and re-verify instead
            # of failing the job for an infra race.
            have = _git(dest, "cat-file", "-e", f"{src_sha}^{{commit}}", timeout=30)
            if have.returncode == 0:
                name = dest_name
                cur = _git(dest, "symbolic-ref", "-q", "--short", "HEAD", timeout=30)
                if (cur.stdout or "").strip() == name:
                    name = f"{branch}-retained-{src_sha[:7]}"
                ur = _git(dest, "update-ref", f"refs/heads/{name}", src_sha, timeout=30)
                if ur.returncode == 0 and _branch_sha(dest, name) == src_sha:
                    log(f"persist {name}: dangling-object fallback named {src_sha[:12]}")
                    persisted.append(name)
                    continue
            errors.append(
                f"{branch}->{dest_name}: rev-parse verify failed "
                f"(expected {src_sha}, got {got or 'missing'})"
            )
            continue
        # Extra check required by the retention contract.
        v = _git(dest, "rev-parse", "--verify", dest_name, timeout=30)
        if v.returncode != 0:
            errors.append(f"{dest_name}: git rev-parse --verify failed after fetch")
            continue
        persisted.append(dest_name)
        log(f"persisted {dest_name} ({src_sha[:12]}) from {src.name} into {dest}")

    if errors:
        raise RuntimeError(
            "failed to persist job refs into %s (workdir must be kept): %s"
            % (dest, "; ".join(errors))
        )
    return persisted


_prune_lock = None
def prune_stale(keep: set[int] | None = None) -> list[int]:
    """Remove job-* dirs that have no live worker and no held lock. Returns pruned ids."""
    # Single-flight: every lane setup() calls this; concurrent prunes
    # stampede git. Losers skip (winner cleans for everyone).
    global _prune_lock
    try:
        lf = open("/root/cios/state/prune-stale.lock", "w")
        fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        _prune_lock = lf
    except OSError:
        return []
    try:
        return _prune_stale_inner(keep)
    finally:
        try: lf.close()
        except Exception: pass
        _prune_lock = None

def _prune_stale_inner(keep: set[int] | None = None) -> list[int]:
    keep = set(keep or []) | live_job_ids()
    pruned = []
    if not WORK_ROOT.is_dir():
        return pruned
    for p in sorted(WORK_ROOT.glob("job-*")):
        if not p.is_dir() and not p.is_symlink():
            continue
        try:
            jid = int(p.name.split("-", 1)[1])
        except ValueError:
            continue
        if jid in keep or jid in _LOCKS:
            continue
        if _is_locked_by_other(jid):
            continue
        try:
            age = time.time() - p.stat().st_mtime
        except OSError:
            age = 99999
        if age < STALE_UNLOCKED_SEC:
            continue
        # Probe the lock one more time, then remove only if we can take it.
        # Taking the lock is sufficient proof no other worker owns this dir.
        # Do not probe with a second flock() on another fd: Linux flock is
        # per file-description, so the probe would block on our own lock.
        lf = _acquire(jid, blocking=False)
        if lf is None:
            continue
        try:
            if _is_git_worktree(p):
                try:
                    persist_job_refs(p)
                except Exception as e:
                    log(f"prune skipped {p.name}: persist failed: {e}")
                    continue
            _rmtree_safe(p)
            if not p.exists():
                pruned.append(jid)
                log(f"pruned stale {p}")
        finally:
            _release(jid, lf, remove_file=True)
    return pruned


_clone_slot = None
def _clone_semaphore_acquire(max_concurrent=2, timeout_s=900):
    # Global clone semaphore (2026-12-20): 13 concurrent clones on
    # 6 cores thrashed everything. flock slot files, wait for a slot.
    global _clone_slot
    deadline = time.time() + timeout_s
    while True:
        for i in range(max_concurrent):
            lf = open(f"/root/cios/state/clone-slot-{i}.lock", "w")
            try:
                fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
                _clone_slot = lf
                return
            except OSError:
                lf.close()
        if time.time() >= deadline:
            return  # fail open rather than wedge the lane
        time.sleep(2)

def _clone_semaphore_release():
    global _clone_slot
    if _clone_slot is not None:
        try: _clone_slot.close()
        except Exception: pass
        _clone_slot = None

def setup(jid: int) -> Path:
    """Create an isolated clone for this job and return its path.

    Holds an exclusive lock until cleanup(jid) in this process. Raises
    RuntimeError without touching the existing dir if another worker
    already owns work/job-<id>.
    """
    jid = int(jid)
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    if jid in _LOCKS:
        dest = job_dir(jid)
        if _is_git_worktree(dest):
            log(f"reusing already-locked {dest} for #{jid}")
            return dest
        # We think we hold it but the dir is gone; rebuild below.
    prune_stale(keep={jid})
    disk_guard(reason=f"clone for job {jid}")
    lf = _LOCKS.get(jid)
    if lf is None:
        lf = _acquire(jid, blocking=False)
        if lf is None:
            dest = job_dir(jid)
            raise RuntimeError(
                f"work/job-{jid} is in use by another worker; not clobbering {dest}"
            )
        _LOCKS[jid] = lf
    dest = job_dir(jid)
    try:
        if dest.exists() or dest.is_symlink():
            _rmtree_safe(dest)
        _clone_semaphore_acquire()
        try:
            _clone_into(dest)
        finally:
            _clone_semaphore_release()
    except Exception as e:
        try:
            _rmtree_safe(dest)
        except Exception:
            pass
        _LOCKS.pop(jid, None)
        _release(jid, lf, remove_file=True)
        raise
    log(f"prepared {dest} for #{jid} (disk {disk_status()})")
    return dest


def cleanup(jid: int) -> None:
    """Remove work/job-<id> only if this process holds the setup() lock.

    A different worker (mesh vs priority-cycle) must never delete a live
    job dir out from under a still-running git -C.

    Unique job branches are persisted into REFERENCE and verified before
    the directory is removed. If persist fails, the workdir is left in
    place and the error is raised.
    """
    jid = int(jid)
    dest = job_dir(jid)
    lf = _LOCKS.pop(jid, None)
    if lf is None:
        # Do not rmtree a dir we do not own — that was the rc=128 race.
        if dest.exists():
            log(f"cleanup skipped {dest.name}: this process does not hold the workdir lock")
        return
    try:
        if dest.exists() and _is_git_worktree(dest):
            persist_job_refs(dest)
        _rmtree_safe(dest)
        if dest.exists():
            log(f"cleanup leftover {dest}")
        else:
            log(f"cleaned {dest.name}")
    except Exception as e:
        log(f"cleanup aborted for {dest.name}: {e}; leaving workdir in place")
        raise
    finally:
        _release(jid, lf, remove_file=not dest.exists())


def load_dev_practices(limit: int = 1200) -> str:
    """Compact lessons for prompts. Never includes secrets."""
    for path in (
        CIOS / "knowledge" / "dev-practices.md",
        Path("/root/cios/knowledge/dev-practices.md"),
        Path.home() / "cios" / "knowledge" / "dev-practices.md",
    ):
        try:
            if not path.is_file():
                continue
            text = path.read_text(errors="replace").strip()
            if not text:
                continue
            if len(text) > limit:
                # Prefer a trailing Lessons section if present.
                idx = text.lower().rfind("\n## ")
                if idx > 0 and len(text) - idx < limit:
                    text = text[idx + 1 :]
                else:
                    text = text[:limit] + "\n[truncated; full file: knowledge/dev-practices.md]"
            return text
        except Exception:
            continue
    return ""


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "status":
        print(disk_status())
        print("live", live_job_ids())
        print("locks_held", sorted(_LOCKS))
    elif cmd == "prune":
        print("pruned", prune_stale())
    elif cmd == "setup":
        print(setup(int(sys.argv[2])))
    elif cmd == "cleanup":
        cleanup(int(sys.argv[2]))
    else:
        sys.exit("usage: job_worktree.py status|prune|setup ID|cleanup ID")
