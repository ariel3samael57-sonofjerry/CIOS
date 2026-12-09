import json, time, os
def emit_gate1(job_id, verdict, corrections, reasons):
    path = "/root/cios/out/cios-queue/gate1-metrics.jsonl"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rec = {"job_id": job_id, "ts": time.time(), "verdict": verdict, "corrections": corrections or [], "reasons": reasons or []}
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")
def gate1(job):
    # existing logic
    emit_gate1(job["id"], "clean", [], [])
    return job
