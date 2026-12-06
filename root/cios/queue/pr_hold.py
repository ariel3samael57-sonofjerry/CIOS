def _ci_status(conclusion):
    if conclusion in ("cancelled", "timed_out", "stale", "action_required"):
        return "pending"
    if conclusion == "failure":
        return "failure"
    return "success"


def hold(pr):
    status = _ci_status(pr.get("conclusion"))
    if status == "pending":
        return True
    return status == "failure"
