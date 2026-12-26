"""Thin, safe wrapper for calling the LLM backend (cios-model) from evolve loops.

Design (Adam, 2026-11-30: ALL evolves use the LLM backend):
- Every call goes through /root/cios/bin/cios-model, so the quota-ranked
  chain, per-backend daily caps, backoff, and usage counting all apply.
  No backend is ever called directly and none is hard-coded.
- Backends reserved for other work are excluded by passing a filtered
  CIOS_BACKEND_CHAIN to the subprocess. Default exclusion: "xai", which
  Adam reserved for jobs that need a bigger model (daily cap 20) -- the
  small advisory calls in evolve must not eat that cap.
- Never raises: any failure (no backend available, timeout, empty or
  unparsable output) returns None so the caller continues without the LLM.
- Never logs or sends secrets: prompts are data the caller builds
  (genomes, directives, ledger summaries). Keys, .env, wallets, and
  personal files are never in a prompt; cios-model itself also redacts
  and refuses them.

Callers bound the work: one call per evolve run, a small max_tokens, and
a hard subprocess timeout well inside the run's budget.
"""

from __future__ import annotations

import configparser
import json
import os
import subprocess

MODEL_BIN = os.environ.get("CIOS_MODEL_BIN", "/root/cios/bin/cios-model")
QUEUE_CONFIG = os.environ.get(
    "CIOS_QUEUE_CONFIG", os.path.expanduser("~/cios/queue/config.ini"))
DEFAULT_CHAIN = ("gemini, groq, cloudflare, openrouter, "
                 "pollinations, speka, local")


def chain_without(exclude=("xai",)) -> str:
    """Backend chain from the queue config, minus the excluded backends."""
    raw = ""
    try:
        c = configparser.ConfigParser()
        c.read(QUEUE_CONFIG)
        if c.has_section("model"):
            raw = c.get("model", "backend_chain", fallback="") or ""
    except Exception:
        raw = ""
    if not raw.strip():
        raw = DEFAULT_CHAIN
    out = []
    for part in raw.split(","):
        b = part.strip().lower()
        if b and b not in out and b not in set(exclude):
            out.append(b)
    return ", ".join(out) if out else "local"


def call_model(prompt, max_tokens=600, timeout=180,
               exclude_backends=("xai",), log=None) -> str | None:
    """One cios-model call. Returns the reply text, or None on any failure."""
    if not prompt or not prompt.strip():
        return None
    env = dict(os.environ)
    env["CIOS_BACKEND_CHAIN"] = chain_without(exclude_backends)
    try:
        p = subprocess.run(
            [MODEL_BIN, "-n", str(int(max_tokens))],
            input=prompt, capture_output=True, text=True,
            timeout=timeout, env=env)
    except Exception as exc:  # timeout, missing binary, OSError
        if log:
            log("model_call: cios-model failed (%s)" % type(exc).__name__)
        return None
    if p.returncode != 0 or not (p.stdout or "").strip():
        if log:
            err = (p.stderr or "").strip().splitlines()
            log("model_call: cios-model rc=%s %s"
                % (p.returncode, err[-1][:160] if err else ""))
        return None
    return p.stdout.strip()


def extract_json(text):
    """Best-effort JSON object extraction from model output.

    Handles ```json fences, leading/trailing prose, and bare JSON.
    Returns the parsed dict, or None.
    """
    if not text or not isinstance(text, str):
        return None
    s = text.strip()
    if s.startswith("```"):
        lines = s.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    start = s.find("{")
    end = s.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        obj = json.loads(s[start:end + 1])
    except Exception:
        return None
    return obj if isinstance(obj, dict) else None
