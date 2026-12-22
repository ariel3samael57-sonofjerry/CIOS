# security/detect/collector.py

import os
import subprocess

def collect_sshfp():
    """Collect SSH fingerprints from the system."""
    sshd_path = "/usr/sbin/sshd"
    if not os.path.exists(sshd_path):
        return []

    try:
        result = subprocess.run([sshd_path, "-V"], capture_output=True, text=True, check=True)
        client_version = result.stdout.strip()
        fingerprint = generate_fingerprint(client_version)
        return [fingerprint]
    except subprocess.CalledProcessError as e:
        print(f"Failed to get SSH client version: {e}")
        return []

def generate_fingerprint(version_string):
    """Generate an SSH fingerprint from the client version string."""
    # Simplified example: just use the version string as the fingerprint
    return version_string.replace(" ", "_")

if __name__ == "__main__":
    fingerprints = collect_sshfp()
    for fp in fingerprints:
        print(fp)
