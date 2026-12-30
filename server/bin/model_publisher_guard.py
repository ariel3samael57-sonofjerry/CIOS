#!/usr/bin/env python3
"""Fail-closed HF model publisher guard. Provenance only, not safety guarantee.
Usage: model_publisher_guard.py check <publisher/repo>  (exit 0 pass, 2 blocked)
       model_publisher_guard.py refresh-lookalikes
New publishers require user approval: edit allowlist only on approval."""
import json,sys,urllib.request,urllib.error,datetime,os
ALLOW={"Qwen","arielsamael","JetBrains","deepseek-ai","openai"}
STATE="/root/cios/state/model-publisher-quarantine.jsonl"
def log(repo,verdict,reason):
    os.makedirs(os.path.dirname(STATE),exist_ok=True)
    with open(STATE,"a") as f: f.write(json.dumps({"date":datetime.datetime.now(datetime.timezone.utc).isoformat(),"repo":repo,"verdict":verdict,"reason":reason})+"\n")
def check(repo,kind="models"):
    if "/" not in repo: log(repo,"blocked","malformed repo id"); print(f"BLOCKED {repo}: malformed"); return 2
    pub=repo.split("/")[0]
    if pub not in ALLOW:
        log(repo,"blocked",f"publisher {pub} not in allowlist (new publishers need user approval)")
        print(f"BLOCKED {repo}: publisher not allowlisted"); return 2
    try:
        hdr={"User-Agent":"cios-publisher-guard/1"}
        try:
            for _l in open("/root/.config/cios/hf.env"):
                if _l.strip().startswith(("HF_TOKEN=","export HF_TOKEN=")):
                    hdr["Authorization"]="Bearer "+_l.strip().split("=",1)[1].strip().strip('"').strip("'")
        except Exception: pass
        req=urllib.request.Request(f"https://huggingface.co/api/{kind}/{repo}",headers=hdr)
        d=json.load(urllib.request.urlopen(req,timeout=20))
    except Exception as e:
        log(repo,"blocked",f"unverifiable metadata: {e}"); print(f"BLOCKED {repo}: unverifiable ({e})"); return 2
    if d.get("author")!=pub or d.get("id")!=repo:
        log(repo,"blocked",f"author/id mismatch author={d.get('author')} id={d.get('id')}")
        print(f"BLOCKED {repo}: author/id mismatch"); return 2
    print(f"PASS {repo}: publisher verified (provenance only, not safety guarantee)"); return 0
def refresh():
    d=json.load(urllib.request.urlopen("https://huggingface.co/api/models?search=Qwen4-27B&limit=1000",timeout=30))
    bad=[x["id"] for x in d if not x["id"].startswith("Qwen/")]
    for r in bad: log(r,"quarantined","Qwen4-27B lookalike: publisher is not Qwen")
    print(f"lookalikes={len(bad)} total={len(d)} qwen_owned={len(d)-len(bad)}"); return 0
if __name__=="__main__":
    if len(sys.argv)>=3 and sys.argv[1]=="check": sys.exit(check(sys.argv[2]))
    if len(sys.argv)>=3 and sys.argv[1]=="check-dataset": sys.exit(check(sys.argv[2],"datasets"))
    if len(sys.argv)>=2 and sys.argv[1]=="refresh-lookalikes": sys.exit(refresh())
    print(__doc__); sys.exit(2)
