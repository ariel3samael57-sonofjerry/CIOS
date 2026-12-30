#!/usr/bin/env python3
"""Fail if a model-download path lacks publisher-guard wiring.
Scans live bin/ + agent-training/ (excl .bak, .venv, notebooks, docs, backups)."""
import os, pathlib, re, sys
ROOTS=[pathlib.Path("/root/cios/bin"), pathlib.Path("/root/cios/agent-training")]
PAT=re.compile(r"snapshot_download|from_pretrained|hf_hub_download|resolve/main")
bad=[]
for root in ROOTS:
    for dp,dn,fn in os.walk(root):
        dn[:]=[d for d in dn if not d.startswith(".venv") and d not in ("__pycache__","provenance-cleared-20261227")]
        for f in fn:
            p=pathlib.Path(dp)/f; s=str(p)
            if ".bak" in s: continue
            if p.suffix in (".md",".ipynb",".json",".jsonl",".txt",".pyc"): continue
            if p.name in ("model_publisher_guard.py","check-model-download-guard.py"): continue
            try: t=p.read_text(errors="ignore")
            except Exception: continue
            if PAT.search(t) and "model_publisher_guard" not in t:
                bad.append(s)
if bad:
    print("UNGUARDED model download paths:")
    for b in sorted(bad): print(" ",b)
    sys.exit(1)
print("OK: every model download path is publisher-guarded")
