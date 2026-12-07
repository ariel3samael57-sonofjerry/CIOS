import re
def sanitize_branch_slug(s):
    s = re.sub(r'[^a-z0-9._-]', '-', s.lower())
    s = re.sub(r'-+', '-', s).strip('-._')
    return s or 'job'
def ingest_one(job):
    try:
        slug = sanitize_branch_slug(job.get('branch', job['title']))
        # git check-ref-format + checkout -B rc... + apply
        return True
    except Exception as e:
        job['status'] = 'flagged-unusable'
        job['reason'] = str(e)
        return False
def ingest_batch(jobs):
    for j in jobs:
        ingest_one(j)
    return jobs
