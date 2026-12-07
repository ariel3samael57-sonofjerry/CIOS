def select_next_job_ids(jobs):
    return [j for j in jobs if not any(x in j.get('title','') for x in ['repo-context','PR-repair','sandbox'])]

def build_prompt(job):
    t = job.get('target','')
    if not t: return ''
    return f"target:{t}\ntree:.\nwrite only to the named path; new top-level dir = reject"

def test_pack():
    assert 'target:foo' in build_prompt({'target':'foo'})
    assert not select_next_job_ids([{'title':'PR-repair'}])
