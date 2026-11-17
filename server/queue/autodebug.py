#!/usr/bin/env python3
"""Auto-debug failed or pending CIOS queue jobs.

Collects logs (redacted), asks the model to diagnose and fix, applies the
matching repair, and records patterns for the planner. Mid/hard debugging
uses remotes ranked by remaining daily quota. Easy failures may try the
local model first, then remotes if quota remains.
Never prints keys. Respects the load guard and daily caps.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

Q = Path.home() / "cios" / "queue"
sys.path.insert(0, str(Q))

HOME = Path.home()
CIOS = HOME / "cios"
MODEL = CIOS / "bin" / "cios-model"
PATTERNS = CIOS / "out" / "cios-queue" / "failure-patterns.json"
MAX_DEBUG = 3
CLASSES = ("patch-format", "test failure", "CI/env", "prompt too large", "model output bad", "toolchain-missing")
EASY_KINDS = {"doc", "test", "test_vectors"}

REDACT = [
    re.compile(r"(?i)(api[_-]?key|secret|password|token|authorization)\s*[=:]\s*\S+"),
    re.compile(r"(?i)bearer\s+[a-z0-9._\-]+"),
    re.compile(r"\b(ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]+"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{10,}"),
    re.compile(r"\bAIza[0-9A-Za-z\-_]{20,}"),
    re.compile(r"\bxai-[A-Za-z0-9_\-]{10,}"),
    re.compile(r"\bgsk_[A-Za-z0-9]+"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
]


def redact(text: str) -> str:
    text = text or ""
    for rx in REDACT:
        text = rx.sub("[REDACTED]", text)
    return text


def is_easy_job(job) -> bool:
    if not job:
        return False
    return (job["size"] == "S"
            and (job["min_model"] or "tiny") == "tiny"
            and (job["kind"] or "") in EASY_KINDS)


def debug_attempts(c, jid) -> int:
    import cq
    try:
        return int(cq.meta_get(c, f"debug:{jid}", "0") or 0)
    except Exception:
        return 0


def bump_debug_attempts(c, jid) -> int:
    import cq
    n = debug_attempts(c, jid) + 1
    cq.meta_set(c, f"debug:{jid}", n)
    c.commit()
    return n


def quota_chain(include_local=False) -> str:
    r = subprocess.run([str(MODEL), "--quota-chain"], capture_output=True, text=True, timeout=20)
    ranked = (r.stdout or "").strip()
    if include_local:
        return ("local, " + ranked) if ranked else "local"
    return ranked


def remotes_have_quota() -> bool:
    return bool(quota_chain())


def load_guard_ok() -> tuple:
    g = CIOS / "bin" / "cios-load-guard"
    if not g.is_file():
        return True, "ok"
    r = subprocess.run(["python3", str(g)], capture_output=True, text=True, timeout=20)
    msg = (r.stdout or r.stderr or "").strip() or ("ok" if r.returncode == 0 else "skip")
    return r.returncode == 0, msg


def _trim(text: str, n: int = 4000) -> str:
    text = redact(text or "")
    if len(text) <= n:
        return text
    return text[: n // 2] + "\n...[trimmed]...\n" + text[-n // 2 :]


def collect(run_dir, result: str = "", title: str = "") -> str:
    rd = Path(run_dir) if run_dir else None
    parts = [f"# Failure bundle\n\nTitle: {title}\nResult: {_trim(result, 800)}\n"]
    if rd and rd.is_dir():
        for name in ("cycle.log", "skynet.log", "model-reply.txt", "model.patch", "prompt.txt", "apply.err", "host-gate.log"):
            p = rd / name
            if p.is_file():
                cap = 2500 if name == "prompt.txt" else 4000
                parts.append(f"## {name}\n```\n{_trim(p.read_text(errors='replace'), cap)}\n```\n")
    ci = fetch_ci_logs(rd, result)
    if ci:
        parts.append(ci)
    return "\n".join(parts)


def fetch_ci_logs(run_dir, result: str = "", repo: str = "") -> str:
    """Failed GitHub Actions steps only, trimmed and redacted. Best-effort; never prints keys."""
    gh = Path("/usr/bin/gh")
    if not gh.is_file() and not Path.home().joinpath(".local/bin/gh").is_file():
        # still try PATH
        pass
    meta = {}
    if run_dir:
        mp = Path(run_dir) / "meta.json"
        if mp.is_file():
            try:
                meta = json.loads(mp.read_text())
            except Exception:
                meta = {}
    branch = (meta.get("branch") or "") if isinstance(meta, dict) else ""
    m = re.search(r"https://github.com/([^/\s]+/[^/\s]+)/actions/runs/(\d+)", result or "")
    run_id = m.group(2) if m else ""
    repo = repo or (m.group(1) if m else "")
    if not repo:
        repo = "ariel3samael57-sonofjerry/CIOS"
    cmd_base = ["gh"]
    try:
        if run_id:
            r = subprocess.run(cmd_base + ["run", "view", run_id, "--repo", repo, "--log-failed"],
                               capture_output=True, text=True, timeout=45)
        else:
            args = ["run", "list", "--repo", repo, "--status", "failure", "--limit", "3",
                    "--json", "databaseId,headBranch,conclusion,url"]
            if branch:
                args.extend(["--branch", branch])
            r = subprocess.run(cmd_base + args, capture_output=True, text=True, timeout=30)
            if r.returncode != 0 or not (r.stdout or "").strip():
                return ""
            rows = json.loads(r.stdout)
            if not rows:
                return ""
            run_id = str(rows[0].get("databaseId") or "")
            if not run_id:
                return ""
            r = subprocess.run(cmd_base + ["run", "view", run_id, "--repo", repo, "--log-failed"],
                               capture_output=True, text=True, timeout=45)
        if r.returncode != 0:
            return ""
        text = redact(r.stdout or "")
        # keep failed-step chunks; drop successful noise
        return "## CI failed steps\n```\n" + _trim(text, 4000) + "\n```\n"
    except Exception:
        return ""


def classify_heuristic(bundle: str, result: str) -> str:
    b = (result or "") + "\n" + (bundle or "")
    if re.search(r"command not found|No such file or directory|not found in PATH|\brustc\b.*not found|\bcargo\b.*not found|g\+\+: command|solc: command|nasm: command|tsc: command|qemu-system-x86|ModuleNotFoundError|pip install|needs? a (compiler|toolchain)|toolchain-missing", b, re.I):
        return "toolchain-missing"
    if re.search(r"prompt exceeds|too large|16384|60000", b, re.I):
        return "prompt too large"
    if re.search(r"diff does not apply|corrupt patch|no unified diff|3-way merge|patch failed", b, re.I):
        return "patch-format"
    if re.search(r"host gate failed|test(s)? failed|\bFAILED\b|assert", b, re.I):
        return "test failure"
    if re.search(r"Actions|workflow|CI:|lint|setup-java|sdkmanager", b, re.I):
        return "CI/env"
    if re.search(r"timed out|empty candidate|unusable model|identical answer|ERROR llm", b, re.I):
        return "model output bad"
    return "model output bad"


def _parse_diagnosis(text: str, fallback: str) -> dict:
    cls = fallback
    cm = re.search(r"(?im)^\s*CLASS:\s*(.+)$", text or "")
    if cm:
        raw = cm.group(1).strip().lower()
        for c in CLASSES:
            if c.lower() in raw:
                cls = c
                break
    else:
        for c in CLASSES:
            if re.search(re.escape(c), text or "", re.I):
                cls = c
                break
    m = re.search(r"(?ms)^(diff --git .*|--- (?:a/|/dev/null).*)", text or "")
    patch = text[m.start():] if m else ""
    fix = None
    fm = re.search(r"(?im)^\s*FIX:\s*(.+)$", text or "")
    if fm:
        fr = fm.group(1).strip().lower()
        for f in ("regenerated patch", "split job", "smaller context", "CI fix PR", "ci fix pr", "install tool"):
            if f.lower() in fr:
                fix = "CI fix PR" if f.lower() == "ci fix pr" else f
                break
    if not fix:
        fix = "regenerated patch" if patch else {
            "prompt too large": "smaller context",
            "test failure": "regenerated patch",
            "CI/env": "CI fix PR",
            "patch-format": "regenerated patch",
            "model output bad": "smaller context",
        }.get(cls, "regenerated patch")
    return {"class": cls, "fix": fix, "patch": patch, "raw": text or ""}


def diagnose(bundle: str, chain: str, result: str = "") -> dict:
    fallback = classify_heuristic(bundle, result)
    if not chain:
        return {"class": fallback, "fix": "none", "patch": "", "raw": "no backend available", "error": "no chain"}
    prompt = (
        "You are debugging a CIOS dev-queue job on a t3.micro. "
        "Diagnose the failure and propose a fix.\n"
        "Reply with:\n"
        "CLASS: one of: patch-format | test failure | CI/env | prompt too large | model output bad | toolchain-missing\n"
        "FIX: one of: regenerated patch | split job | smaller context | CI fix PR | install tool\n"
        "NOTES: one short paragraph.\n"
        "If FIX is regenerated patch or CI fix PR, append a unified git diff "
        "(--- a/ / +++ b/) that applies with git apply.\n"
        "No secrets, no keys, no live trading, no mainnet, no wallets.\n\n"
        + _trim(bundle, 12000)
    )
    env = dict(os.environ)
    env["CIOS_BACKEND_CHAIN"] = chain
    for k in list(env):
        if re.search(r"(KEY|TOKEN|SECRET|PASSWORD)", k, re.I):
            if k not in ("CIOS_BACKEND_CHAIN", "CIOS_QUEUE_CONFIG", "CIOS_MODEL_USAGE") and not k.startswith("SKYNET_LLM"):
                env.pop(k, None)
    r = subprocess.run(
        [str(MODEL), "-n", "4096", prompt],
        capture_output=True, text=True, timeout=240, env=env,
    )
    out = redact((r.stdout or "").strip())
    err = redact((r.stderr or "").strip()[-400:])
    if r.returncode != 0 or out.startswith("ERROR ") or out.startswith("cios-model:"):
        return {
            "class": fallback,
            "fix": "smaller context" if fallback != "patch-format" else "regenerated patch",
            "patch": "",
            "raw": out or err,
            "error": err or ("exit %s" % r.returncode),
        }
    d = _parse_diagnosis(out, fallback)
    d["error"] = ""
    return d


def record_pattern(cls: str, hint: str, jid: int) -> None:
    PATTERNS.parent.mkdir(parents=True, exist_ok=True)
    data = {"updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "patterns": []}
    if PATTERNS.exists():
        try:
            data = json.loads(PATTERNS.read_text())
        except Exception:
            pass
    patterns = data.get("patterns") or []
    found = None
    for p in patterns:
        if p.get("class") == cls:
            found = p
            break
    if not found:
        found = {"class": cls, "hint": hint, "examples": [], "count": 0}
        patterns.append(found)
    found["count"] = int(found.get("count") or 0) + 1
    if hint:
        found["hint"] = hint
    ex = found.setdefault("examples", [])
    if jid not in ex:
        ex.append(jid)
        found["examples"] = ex[-12:]
    data["patterns"] = patterns
    data["updated"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    tmp = PATTERNS.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n")
    tmp.replace(PATTERNS)


def patterns_for_planner() -> str:
    if not PATTERNS.exists():
        return ""
    try:
        data = json.loads(PATTERNS.read_text())
    except Exception:
        return ""
    lines = ["Known failure patterns (avoid repeating these in new jobs):"]
    for p in data.get("patterns") or []:
        lines.append("- %s: %s (seen %sx)" % (p.get("class"), p.get("hint") or "", p.get("count", 0)))
    return "\n".join(lines)


def next_debug_jobs(c, limit=10):
    """Easy failed/pending jobs first, then harder ones. debug attempts < 3."""
    import cq
    tnow = time.time()
    rows = c.execute(
        "SELECT * FROM jobs WHERE state IN ('failed','pending') AND paused=0 "
        "AND result IS NOT NULL AND result != '' AND next_try_at<=? "
        "ORDER BY id",
        (tnow,),
    ).fetchall()
    easy, hard = [], []
    for row in rows:
        if debug_attempts(c, row["id"]) >= MAX_DEBUG:
            continue
        if not (row["result"] or "").strip():
            continue
        if row["state"] == "pending" and not re.search(
            r"unusable|error:|timed out|does not apply|prompt exceeds|failed",
            row["result"] or "", re.I,
        ):
            continue
        (easy if is_easy_job(row) else hard).append(row)
    return (easy + hard)[:limit]


def hint_for(cls: str, fix: str) -> str:
    return {
        "toolchain-missing": "Install only from the allowlist via ~/cios/bin/cios-toolchain (dnf, venv pip, official GitHub releases with checksums). No curl|bash. Stay under 70% disk and the 2GB ~/cios/tools budget. No mainnet or wallet tools.",
        "patch-format": "Emit a recountable unified diff (--- a/ +++ b/) that applies with git apply; avoid 3-way when blobs are missing; include complete hunks.",
        "test failure": "Keep the host or unit test passing; match existing style; do not over-reach.",
        "CI/env": "Change only the workflow or CI deps; do not weaken tests to hide failures.",
        "prompt too large": "Keep new job context small; one target file; do not paste huge trees.",
        "model output bad": "Ask for a short, strict unified diff; smaller prompt; no long reasoning.",
    }.get(cls, fix or cls)
