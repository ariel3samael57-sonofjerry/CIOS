import subprocess
import re

LOW_SPACE_THRESHOLD = 1024 * 1024 * 1024  # 1 GiB

def get_free_space(remote_name, run_cmd=None):
    """
    Get free space for a remote using rclone about.
    Returns free space in bytes.
    """
    if run_cmd is None:
        run_cmd = subprocess.run

    cmd = ["rclone", "about", remote_name, "--json"]
    result = run_cmd(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"rclone about failed for {remote_name}: {result.stderr}")

    import json
    data = json.loads(result.stdout)

    # rclone about returns 'bytes' as total size, 'used' as used space
    # Free space = bytes - used
    total_bytes = data.get('bytes', 0)
    used_bytes = data.get('used', 0)
    free_bytes = total_bytes - used_bytes

    return free_bytes

def check_low_space(remote_name, run_cmd=None):
    """
    Check if free space is below 1 GiB.
    Returns True if low space, False otherwise.
    """
    free_bytes = get_free_space(remote_name, run_cmd=run_cmd)
    return free_bytes < LOW_SPACE_THRESHOLD

def route_write(remote_name, path, run_cmd=None):
    """
    Route a write operation via the cios-all union (mfs).
    This is a placeholder for the actual routing logic.
    """
    if check_low_space(remote_name, run_cmd=run_cmd):
        raise RuntimeError(f"Low space on {remote_name}: less than 1 GiB free")

    # In a real implementation, this would route the write to the appropriate remote
    # For now, we just return the path
    return path
