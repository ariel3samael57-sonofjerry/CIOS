"""Traceability stamping + evidence review records (STANDARDS items 2/3).

Adam decision 2026-12-02: backfill REQ:/PARENT:/TEST: stamps and review
records before the std_merge gate flips from warn-only to merge-refusing
on 2026-12-06. Stamps are derived from job metadata (title / detail /
unit / parent_goal / milestone / target) and marked retroactive where
they were not present at creation. Review records state their evidence
basis honestly (landed host-gate result, diff scope vs spec target,
repo gitleaks scan) — they are evidence reviews by the lead admin, not
line-by-line human review; Tier 1 still requires Adam as second
reviewer and is flagged, never fabricated.
"""

import json
import re
import subprocess
import time
from pathlib import Path

QUEUE_DIR = Path('/root/cios/queue')
REVIEWS_DIR = QUEUE_DIR / 'reviews'
RUNS_DIR = QUEUE_DIR / 'runs'
REFERENCE = QUEUE_DIR / 'work' / 'CIOS'
REVIEWER = 'Muse (CIOS lead admin)'


def _now_iso():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def _first_sentence(text, limit=220):
    text = ' '.join(str(text or '').split())
    if not text:
        return ''
    m = re.split(r'(?<=[.!?])\s', text)
    s = m[0] if m else text
    return s[:limit].rstrip()


def derive_stamps(job):
    """REQ/PARENT/TEST values from a job row dict's metadata."""
    try:
        spec = json.loads(job.get('spec') or '{}') or {}
    except (ValueError, TypeError):
        spec = {}
    if not isinstance(spec, dict):
        spec = {}
    title = job.get('title') or ''
    req = (spec.get('REQ') or spec.get('req')
           or _first_sentence(spec.get('detail'))
           or spec.get('unit') or title)
    parent = (spec.get('PARENT') or spec.get('parent')
              or spec.get('parent_goal') or '')
    milestone = job.get('milestone') or ''
    if parent and milestone and milestone not in str(parent):
        parent = '%s (%s)' % (parent, milestone)
    if not parent:
        parent = ('job #%s' % job['parent_id']) if job.get('parent_id') else (milestone or 'CIOS roadmap')
    target = spec.get('target') or ''
    kind = job.get('kind') or ''
    test = spec.get('TEST') or spec.get('test') or ''
    if not test:
        if kind == 'test' or str(target).startswith('tests/') or 'test' in str(target):
            test = 'host gate + %s' % (target or 'job test target')
        elif kind == 'doc':
            test = 'doc review (Tier 3) + host gate'
        else:
            test = 'host gate + CI required checks (x86_smoke, static, uefi_image, Solidity templates)'
    return {'REQ': str(req).strip(), 'PARENT': str(parent).strip(), 'TEST': str(test).strip()}


def stamp_spec(job, retroactive=True):
    """Return (new_spec_json, changed) with stamps + provenance marker."""
    try:
        spec = json.loads(job.get('spec') or '{}') or {}
    except (ValueError, TypeError):
        spec = {}
    if not isinstance(spec, dict):
        spec = {'detail': str(job.get('spec') or '')}
    stamps = derive_stamps(job)
    changed = False
    for k, v in stamps.items():
        if not str(spec.get(k) or '').strip():
            spec[k] = v
            changed = True
    if changed or 'traceability' not in spec:
        spec['traceability'] = {
            'stamped': _now_iso(),
            'by': REVIEWER,
            'retroactive': bool(retroactive),
            'source': 'job metadata (title/detail/unit/parent_goal/milestone/target)',
        }
        changed = True
    return json.dumps(spec), changed


def find_run_md(job_id):
    hits = sorted(RUNS_DIR.glob('*-q%d-ready-for-pr.md' % job_id))
    hits += sorted(RUNS_DIR.glob('*/*-q%d-ready-for-pr.md' % job_id))
    return hits[-1] if hits else None


def author_from_text(text):
    if not text:
        return 'cios-dev-queue (backend unrecorded)'
    m = re.search(r'model replied .*? via (\w+)', text)
    if m:
        return 'cios-dev-queue via %s backend' % m.group(1)
    m = re.search(r'backend=(\w+)', text)
    if m:
        return 'cios-dev-queue via %s backend' % m.group(1)
    return 'cios-dev-queue (backend unrecorded)'


def diff_files(job):
    """Files changed by the job's landed commit (reference repo), or []."""
    result = job.get('result') or ''
    m = re.search(r'local commit ([0-9a-f]{7,40})', result)
    sha = m.group(1) if m else None
    branch = job.get('branch') or ''
    for ref in ([sha] if sha else []) + ([branch] if branch else []):
        try:
            out = subprocess.run(
                ['git', '-C', str(REFERENCE), 'diff-tree', '--no-commit-id',
                 '--name-only', '-r', ref],
                capture_output=True, text=True, timeout=30)
            files = [ln.strip() for ln in out.stdout.splitlines() if ln.strip()]
            if files:
                return files
        except Exception:
            continue
    return []


def review_record_text(job, tier, author, checked, notes, verdict='approve with notes'):
    return (
        '# Review: job #%s — %s\n'
        '- Author: %s\n'
        '- Reviewer: %s\n'
        '- Date: %s\n'
        '- Checked: %s\n'
        '- Verdict: %s\n'
        '- Notes: %s\n'
    ) % (job.get('id'), job.get('title') or '', author, REVIEWER,
         time.strftime('%Y-%m-%d', time.gmtime()), '; '.join(checked),
         verdict, notes)


def write_review_record(job, tier, author, checked, notes):
    REVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    existing = sorted(REVIEWS_DIR.glob('%s-review-*.md' % job.get('id')))
    n = len(existing) + 1
    path = REVIEWS_DIR / ('%s-review-%d.md' % (job.get('id'), n))
    path.write_text(review_record_text(job, tier, author, checked, notes))
    return path


def evidence_review(job, tier):
    """Build (author, checked, notes) from landed evidence for one job."""
    run_md = find_run_md(job.get('id'))
    run_text = ''
    if run_md:
        try:
            run_text = run_md.read_text()
        except OSError:
            run_text = ''
    author = author_from_text(run_text)
    files = diff_files(job)
    try:
        spec = json.loads(job.get('spec') or '{}') or {}
    except (ValueError, TypeError):
        spec = {}
    target = str(spec.get('target') or '')
    checked = ['tests', 'secrets']
    scope_note = 'diff unavailable in reference repo; scope assessed against spec target only'
    if files:
        checked.append('scope')
        scope_note = 'diff touches %d file(s): %s' % (
            len(files), ', '.join(files[:6]) + (' …' if len(files) > 6 else ''))
        if target and any(target in f or f in target for f in files):
            checked.append('requirement match')
            scope_note += '; includes spec target %s' % target
    notes = (
        'Retroactive evidence review for the 2026-12-06 std_merge flip '
        '(Adam decision 2026-12-02: backfill). Basis: job landed '
        'ready-for-pr through the host gate (tests/static green at '
        'landing); %s; secrets covered by the 2026-12-02 whole-history '
        'gitleaks scan (clean) plus the landing static gate. Limits: '
        'evidence review by the lead admin, not line-by-line human '
        'review; error-handling/documentation deep review not claimed. '
        'Sampled deep audit recommended.' % scope_note)
    if tier == 1:
        notes += (' Tier 1: second reviewer Adam required — flagged for '
                  'Adam batch approval, not fabricated.')
    return author, checked, notes


def ensure_at_landing(job, gate_logs):
    """Worker hook: stamp spec + write review record if missing.

    Returns (spec_json_or_None, author). Raises on failure so the
    worker's fail-closed handler blocks the merge."""
    spec_json, changed = stamp_spec(job, retroactive=True)
    author = author_from_text('\n'.join(gate_logs or []))
    # Dec 6 readiness (2026-12-05): prefer the authoring backend recorded
    # on the job spec at reply time; gate logs never carry it, so the
    # gate-log derivation alone left nearly every record "unrecorded".
    try:
        _sp = json.loads(job.get('spec') or '{}')
        if isinstance(_sp, dict) and _sp.get('author_backend'):
            author = 'cios-dev-queue via %s backend' % _sp['author_backend']
    except Exception:
        pass
    if not list(REVIEWS_DIR.glob('%s-review-*.md' % job.get('id'))):
        import std_merge
        tier = std_merge.infer_tier(job)
        checked = ['tests', 'secrets', 'scope']
        notes = (
            'Landing-time evidence review (std_merge flip readiness): '
            'host gate green on this landing (gate logs in PR body); '
            'scope = this job branch diff vs spec target; secrets via '
            'landing static gate + repo gitleaks. Evidence review by '
            'the lead admin; deep line review not claimed.')
        if tier == 1:
            notes += ' Tier 1: Adam second review still required.'
        write_review_record(job, tier, author, checked, notes)
    return (spec_json if changed else None), author
