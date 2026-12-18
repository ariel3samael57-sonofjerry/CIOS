def add_job(morder, deps, priority=0):
    assert isinstance(priority, int) and priority >= 0
    # INSERT ... priority


def apply_children(par):
    add_job(par['morder'], par['deps'], par['priority'])


# other callers audited; top-level remains default 0
