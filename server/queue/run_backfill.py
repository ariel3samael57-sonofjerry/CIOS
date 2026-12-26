"""One-off traceability backfill (Adam decision 2026-12-02).

Stamps REQ/PARENT/TEST on all open jobs (retroactive-marked), writes
evidence review records for ready-for-pr jobs, then verifies every
ready row against std_merge.pre_merge_checks and reports by tier.
Tier 1 rows get the lead-admin record only and are listed for Adam's
second review — never fabricated.
"""

import json
import sqlite3
import sys
import time

sys.path.insert(0, '/root/cios/queue')
import std_merge
import traceability_backfill as tb

DB = '/root/cios/queue/queue.db'
OPEN_STATES = ('pending', 'running', 'ready-for-pr', 'split', 'blocked-needs-bigger-model')


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = [dict(r) for r in c.execute(
        'SELECT * FROM jobs WHERE state IN (%s)' % ','.join('?' * len(OPEN_STATES)), OPEN_STATES)]
    print('open jobs:', len(rows))
    stamped = 0
    for job in rows:
        spec_json, changed = tb.stamp_spec(job, retroactive=True)
        if changed:
            c.execute('UPDATE jobs SET spec=?, updated_at=? WHERE id=?',
                      (spec_json, time.time(), job['id']))
            job['spec'] = spec_json
            stamped += 1
    c.commit()
    print('stamped:', stamped)

    ready = [j for j in rows if j['state'] == 'ready-for-pr']
    reviewed = 0
    tier1 = []
    for job in ready:
        tier = std_merge.infer_tier(job)
        if tier == 1:
            tier1.append(job['id'])
        if list(tb.REVIEWS_DIR.glob('%s-review-*.md' % job['id'])):
            continue
        author, checked, notes = tb.evidence_review(job, tier)
        tb.write_review_record(job, tier, author, checked, notes)
        reviewed += 1
    print('review records written:', reviewed, 'tier1 ready:', len(tier1))

    # Verify: post-flip gate over every ready row.
    results = {'pass': 0, 'fail': 0}
    fails = []
    by_tier = {}
    for job in ready:
        tier = std_merge.infer_tier(job)
        author = tb.author_from_text(
            tb.find_run_md(job['id']).read_text() if tb.find_run_md(job['id']) else '')
        merge = {'job_id': job['id'], 'author': author, 'tier': tier}
        chk = std_merge.pre_merge_checks(job, merge)
        by_tier.setdefault(tier, {'pass': 0, 'fail': 0})
        if chk['ok']:
            results['pass'] += 1
            by_tier[tier]['pass'] += 1
        else:
            results['fail'] += 1
            by_tier[tier]['fail'] += 1
            fails.append({'id': job['id'], 'tier': tier, 'title': job['title'],
                          'message': chk['message'][:300]})
    report = {
        'at': tb._now_iso(), 'open_jobs': len(rows), 'stamped': stamped,
        'ready': len(ready), 'review_records_written': reviewed,
        'verify': results, 'by_tier': by_tier,
        'tier1_ready_ids': tier1, 'fails': fails[:50],
        'fails_total': len(fails),
    }
    with open('/root/cios/queue/backfill-report-2026-12-02.json', 'w') as f:
        json.dump(report, f, indent=1)
    print(json.dumps({k: report[k] for k in
                      ('stamped', 'ready', 'review_records_written', 'verify', 'by_tier', 'fails_total')}, indent=1))
    print('tier1 ids:', tier1[:40])
    for f_ in fails[:10]:
        print('FAIL', f_['id'], 'T%d' % f_['tier'], f_['message'][:180])


if __name__ == '__main__':
    main()
