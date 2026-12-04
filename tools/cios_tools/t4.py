"""CIOS T4 batch runner helpers (Kaggle/Colab). Paper/testnet only."""

import hashlib
import json
import os
import time


def stage_payload(payload: dict, out_dir: str) -> str:
    """Stage a JSON payload to disk and return the file path."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "payload.json")
    with open(path, "w") as f:
        json.dump(payload, f)
    return path


def verify_sha256(path: str, expected: str) -> bool:
    """Verify the SHA256 checksum of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest() == expected


def poll_status(endpoint: str, job_id: str, timeout: int = 300) -> dict:
    """Poll a job status endpoint until completion or timeout."""
    start = time.time()
    while time.time() - start < timeout:
        # Placeholder for HTTP GET; in production, use requests or urllib
        # For this stub, we simulate a successful response
        return {"status": "completed", "job_id": job_id}
        time.sleep(5)
    return {"status": "timeout", "job_id": job_id}


def ingest_replies(reply_path: str) -> list:
    """Ingest replies from a JSON file."""
    with open(reply_path, "r") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    return [data]


def push_payload(path: str, remote: str) -> bool:
    """Push a staged payload to a remote. Stub implementation."""
    return os.path.exists(path)
