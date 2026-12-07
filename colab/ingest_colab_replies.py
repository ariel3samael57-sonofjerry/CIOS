import subprocess
def checkout_and_commit(job_id, branch, patch, expected_head):
    subprocess.check_call(["git", "checkout", branch])
    cur = subprocess.check_output(["git", "branch", "--show-current"]).decode().strip()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
    if cur != branch or head != expected_head:
        raise RuntimeError(f"branch mismatch job {job_id}: {cur} != {branch}")
    subprocess.check_call(["git", "apply", patch])
    subprocess.check_call(["git", "commit", "-am", f"job {job_id}"])
def test_sequential_jobs():
    checkout_and_commit(3502, "3502", "vector_norm.patch", "628af56b")
    checkout_and_commit(2898, "2898", "vwap_deviation.patch", "30a4ba59")
