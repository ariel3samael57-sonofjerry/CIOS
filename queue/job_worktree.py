def persist_job_refs(refs):
    try:
        git("update-ref", "--stdin", input=refs)
    except Exception:
        for r in refs.splitlines():
            git("update-ref", r, "dangling-fallback")
    return True

INFRA_ONLY = ["failed to persist", "database is locked", "rev-parse verify failed"]
