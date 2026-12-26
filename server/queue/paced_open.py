import sys, time
sys.path.insert(0, "/root/cios/queue")
import pr_hold

c = pr_hold.db()
cfg = pr_hold.load_cfg()
target = 302
pace = 45  # seconds between PR creates (secondary rate limit)
failed_ids = []
while True:
    opened = pr_hold.opened_today(c)
    if opened >= target:
        print(f"done: opened_today={opened}", flush=True)
        break
    excl = ""
    if failed_ids:
        excl = " AND r.id NOT IN (%s)" % ",".join(str(i) for i in failed_ids)
    rows = c.execute(
        "SELECT r.* FROM ready_for_pr r LEFT JOIN jobs j ON j.id = r.job_id "
        "WHERE r.status IN ('ready','unpushed') "
        "AND COALESCE(r.attempts,0) < %d" % pr_hold.MAX_ROW_ATTEMPTS + excl +
        " ORDER BY COALESCE(j.morder, 0) ASC, r.id ASC LIMIT 1"
    ).fetchall()
    if not rows:
        print("done: no ready rows", flush=True)
        break
    item = dict(rows[0])
    if (item.get("branch") or "") in ("main", "master"):
        c.execute("UPDATE ready_for_pr SET status='skipped', note=? WHERE id=?",
                  ("refusing to open a PR from the default branch", item["id"]))
        c.commit()
        continue
    ok, msg = pr_hold._default_push(item)
    if not ok:
        # #17280: attempt cap + quarantine, same as resume_batch
        pr_hold._record_failure(c, item, msg)
        c.commit()
        print(f"push fail job {item.get('job_id')}: {msg[:120]}", flush=True)
        failed_ids.append(item["id"])
        continue
    body = {
        "title": item.get("title") or item["branch"],
        "head": item["branch"],
        "base": item.get("base") or "main",
        "body": (item.get("body") or "") + "\n\nQueued during the GitHub Actions minutes hold; opened automatically after 2026-12-01.",
    }
    code, pr = pr_hold._default_gh(cfg, "POST", "/pulls", body)
    if code not in (200, 201) or not (pr or {}).get("number"):
        note = "PR create HTTP %s: %s" % (code, str(pr)[:160])
        print(f"create fail job {item.get('job_id')}: {note[:160]}", flush=True)
        if code in (403, 429):
            c.execute("UPDATE ready_for_pr SET note=? WHERE id=?",
                      (note + " (rate-limited)", item["id"]))
            c.commit()
            print("403: backing off 300s", flush=True)
            time.sleep(300)
            continue
        pr_hold._record_failure(c, item, note)
        c.commit()
        failed_ids.append(item["id"])
        continue
    num, url = pr["number"], pr.get("html_url") or ""
    sha = ((pr.get("head") or {}).get("sha")) or item.get("sha") or ""
    day = pr_hold.now_et().strftime("%Y-%m-%d")
    ts = pr_hold.now_et().timestamp()
    c.execute(
        "UPDATE ready_for_pr SET status='pr-opened', pr_number=?, pr_url=?, sha=?, opened_at=?, opened_day=?, note=? WHERE id=?",
        (num, url, sha, ts, day, "opened PR #%s" % num, item["id"]),
    )
    pr_hold._mark_job(c, item.get("job_id"), "review", pr_url=url, pr_number=num,
                      branch=item["branch"], result="PR #%s opened after pr-hold" % num)
    c.commit()
    print(f"opened PR #{num} for job {item.get('job_id')} (today {opened+1})", flush=True)
    time.sleep(pace)
