def select_next_job_ids(jobs):
    pack = []
    for j in jobs:
        spec = j.get("spec", "")
        tgt = j.get("target", "")
        if any(x in spec + tgt for x in ("Borg", "code-scan", "POLICY", "doc-gate", "repo-sync", "cross-file")):
            continue
        if j.get("embedded_vectors") and not j.get("multi_file"):
            pack.append(j["id"])
    return pack
