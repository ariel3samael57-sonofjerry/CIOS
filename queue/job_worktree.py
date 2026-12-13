def persist_job_refs(refs):
    try:
        git("update-ref", "--stdin", input=refs)
        log("replacing stale branch")
        delete_or_force_push(remote, branch)
    return push(remote, branch)

def push_with_guard(remote, branch, pr_check):
    fetch(remote)
    if branch_exists(remote, branch) and is_stale(remote, branch, pr_check):
    except Exception:
        for r in refs.splitlines():
            git("update-ref", r, "dangling-fallback")
    return True

INFRA_ONLY = ["failed to persist", "database is locked", "rev-parse verify failed"]
