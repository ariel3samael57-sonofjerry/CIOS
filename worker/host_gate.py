from patch_gate import run_gate2
def host_gate(job):
    try:
        res = run_gate2(job.patch)
        if not res.ok:
            return False, res.err
    except Exception as e:
        return False, str(e)
    return True, None
