#!/usr/bin/env python3
"""#17280 recovery sweep for stranded ready_for_pr rows.

Classification (from /tmp/a4_classify.json, produced read-only):
  leave      branch already on origin at row sha
  superseded sha ancestor of main, empty diff, or every changed file
             blob-identical on main (proof recorded in note)
  recovered  object present locally, content not on main: push
             sha -> ec2/recover-<jobid> on GitHub (chunked, verified
             via ls-remote), then row branch updated, status='ready',
             attempts=0 so the pacer can open the PR
  quarantined object nowhere locally: status='quarantined' + reason,
             job -> needs-review if it was ready-for-pr
Preserves content: never deletes worktrees/branches. Stops on
GitHub 403/429 / rate-limit floor. DB writes go through pr_hold
(queue code path), never hand-edited sqlite.
"""
import json, subprocess, sys, time
sys.path.insert(0, "/root/cios/queue")
import pr_hold

REF = "/root/cios/queue/work/CIOS"
CHUNK = 25
RATE_FLOOR = 800

def git(*a, timeout=60):
    return subprocess.run(["git", "-C", REF] + list(a),
                          capture_output=True, text=True, timeout=timeout)

def rate_remaining(cfg):
    rc, rl = pr_hold._default_gh(cfg, "GET", "https://api.github.com/rate_limit")
    if rc != 200 or not isinstance(rl, dict):
        return None, rc
    return int((rl.get("rate") or {}).get("remaining") or 0), rc

def main():
    dry = "--dry-run" in sys.argv
    data = json.load(open("/tmp/a4_classify.json"))
    cls = {r["id"]: r for r in data["rows"]}
    cfg = pr_hold.load_cfg()
    rem, rc = rate_remaining(cfg)
    print("rate remaining", rem, "rc", rc, flush=True)
    if rem is not None and rem < RATE_FLOOR:
        print("STOP rate floor"); return 2
    c = pr_hold.db()
    rows = [dict(r) for r in c.execute(
        "SELECT * FROM ready_for_pr WHERE status IN ('ready','unpushed') ORDER BY id")]
    print("ready+unpushed rows now", len(rows), "classified", len(cls), flush=True)
    counts = {"leave": 0, "superseded": 0, "recovered": 0,
              "quarantined": 0, "unclassified": 0, "push_failed": 0}
    quarantined_ids = []
    to_push = []  # (row, recover_branch)
    for row in rows:
        r = cls.get(row["id"])
        if r is None or r["sha"] != row["sha"]:
            counts["unclassified"] += 1
            print("unclassified row", row["id"], row.get("job_id"), flush=True)
            continue
        if r.get("remote_sha") == row["sha"]:
            counts["leave"] += 1
            if not dry and row["status"] != "ready":
                c.execute("UPDATE ready_for_pr SET status='ready', attempts=0,"
                          " note=? WHERE id=?",
                          ("recovery: branch verified on origin at %s" % row["sha"][:12], row["id"]))
                c.commit()
            continue
        superseded = None
        if r.get("ancestor_of_main"):
            superseded = "sha ancestor of main %s" % data["main"][:12]
        elif r.get("changed_n") == 0:
            superseded = "empty diff vs parent"
        elif (r.get("changed_n", 0) > 0 and
              r.get("files_identical_on_main") == r.get("changed_n")):
            superseded = ("all %d changed file(s) blob-identical on main %s: %s"
                          % (r["changed_n"], data["main"][:12],
                             ", ".join(r.get("changed_files", [])[:5])))
        if superseded:
            counts["superseded"] += 1
            if not dry:
                c.execute("UPDATE ready_for_pr SET status='superseded', note=? WHERE id=?",
                          ("superseded (recovery #17280): " + superseded, row["id"]))
                c.commit()
            continue
        if not r.get("obj_repos"):
            counts["quarantined"] += 1
            quarantined_ids.append((row["id"], row.get("job_id"), row["branch"]))
            if not dry:
                reason = ("quarantined (recovery #17280): commit %s not found in "
                          "any local repo/worktree; content lost" % row["sha"][:12])
                c.execute("UPDATE ready_for_pr SET status='quarantined',"
                          " quarantine_reason=?, note=? WHERE id=?",
                          (reason, reason, row["id"]))
                if row.get("job_id"):
                    jr = c.execute("SELECT state FROM jobs WHERE id=?",
                                   (row["job_id"],)).fetchone()
                    if jr and jr[0] == "ready-for-pr":
                        pr_hold._mark_job(c, row["job_id"], "needs-review",
                                          result=reason[:500])
                c.commit()
            continue
        recover = "ec2/recover-%s" % (row.get("job_id") or ("row%d" % row["id"]))
        if r.get("recover_sha") == row["sha"]:
            to_push.append((row, recover, True))  # already pushed, just relabel
        else:
            to_push.append((row, recover, False))
    print("pre-push counts", counts, "to_push", len(to_push), flush=True)
    if dry:
        print("dry-run; quarantined", quarantined_ids); return 0
    # ensure objects are in REF (fetch from obj repo by branch ref if needed)
    for row, recover, already in to_push:
        r = cls[row["id"]]
        if REF in r["obj_repos"]:
            continue
        fetched = False
        for repo in r["obj_repos"]:
            # fetch the sha directly (local path fetch allows tip sha)
            fr = git("fetch", repo, row["sha"], timeout=60)
            if fr.returncode == 0:
                fetched = True; break
            br = r.get("branch_repos", {}).get(repo)
            if br:
                fr = git("fetch", repo, "+refs/heads/%s:refs/heads/%s" % (row["branch"], recover), timeout=60)
                if fr.returncode == 0:
                    fetched = True; break
        print("fetch into REF row", row["id"], "ok", fetched, flush=True)
    # Verify already-pushed recover branches in ONE ls-remote and
    # relabel immediately (per-chunk relabel below too): a timeout
    # mid-sweep must never lose track of pushed branches.
    patterns = ["refs/heads/%s" % rec for _row, rec, _a in to_push]
    lr = git("ls-remote", "origin", *patterns, timeout=180)
    remote = {}
    for line in lr.stdout.splitlines():
        sha, ref = line.split()
        remote[ref.replace("refs/heads/", "")] = sha
    pending = []
    for row, rec, _already in to_push:
        if remote.get(rec) == row["sha"]:
            c.execute("UPDATE ready_for_pr SET branch=?, status='ready', attempts=0,"
                      " quarantine_reason=NULL, note=? WHERE id=?",
                      (rec, "recovered (#17280): %s verified on origin at %s"
                            % (rec, row["sha"][:12]), row["id"]))
            counts["recovered"] += 1
        else:
            pending.append((row, rec))
    c.commit()
    print("already verified+relabelled", counts["recovered"],
          "pending push", len(pending), flush=True)
    done_relabel = []
    for i in range(0, len(pending), CHUNK):
        chunk = pending[i:i + CHUNK]
        rem, rc = rate_remaining(cfg)
        print("chunk", i // CHUNK, "size", len(chunk), "rate", rem, flush=True)
        if rem is not None and rem < RATE_FLOOR:
            print("STOP rate floor at chunk", i // CHUNK)
            counts["push_failed"] += len(pending) - i
            break
        refspecs = ["%s:refs/heads/%s" % (row["sha"], rec) for row, rec in chunk]
        try:
            pr = git("push", "origin", *refspecs, timeout=300)
        except subprocess.TimeoutExpired:
            print("push chunk timeout"); counts["push_failed"] += len(chunk); continue
        err = (pr.stderr or "") + (pr.stdout or "")
        if pr.returncode != 0 and ("403" in err or "429" in err or "rate limit" in err.lower()):
            print("STOP rate-limit in push output:", err[-300:])
            counts["push_failed"] += len(pending) - i
            break
        print("push rc", pr.returncode, err[-200:].replace("\n", " "), flush=True)
        # verify chunk via one ls-remote
        patterns = ["refs/heads/%s" % rec for _row, rec in chunk]
        lr = git("ls-remote", "origin", *patterns, timeout=120)
        remote = {}
        for line in lr.stdout.splitlines():
            sha, ref = line.split()
            remote[ref.replace("refs/heads/", "")] = sha
        for row, rec in chunk:
            if remote.get(rec) == row["sha"]:
                c.execute("UPDATE ready_for_pr SET branch=?, status='ready', attempts=0,"
                          " quarantine_reason=NULL, note=? WHERE id=?",
                          (rec, "recovered (#17280): pushed %s -> %s, verified on origin"
                                % (row["sha"][:12], rec), row["id"]))
                counts["recovered"] += 1
            else:
                counts["push_failed"] += 1
                print("verify failed row", row["id"], rec, remote.get(rec), flush=True)
        c.commit()
        time.sleep(2)
    for row, rec in done_relabel:
        c.execute("UPDATE ready_for_pr SET branch=?, status='ready', attempts=0,"
                  " quarantine_reason=NULL, note=? WHERE id=?",
                  (rec, "recovered (#17280): pushed %s -> %s, verified on origin; "
                        "was %s" % (row["sha"][:12], rec, row["branch"]), row["id"]))
        counts["recovered"] += 1
    c.commit()
    print("FINAL", counts, flush=True)
    print("quarantined_ids", quarantined_ids, flush=True)
    after = {r[0]: r[1] for r in c.execute(
        "SELECT status, COUNT(*) FROM ready_for_pr GROUP BY status")}
    print("status after", after, flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
