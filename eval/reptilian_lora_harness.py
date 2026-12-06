#!/usr/bin/env python3
"""Evaluation harness for the Reptilian LoRA adapter (queue job #620).

Scores a model's answers to `reptilian_prompts.jsonl`:

* ``codegen`` prompts: the reply must contain every ``must_contain`` marker
  and none of the ``must_not_contain`` markers (guards against Python/Rust
  leaking in). When a ``rept`` binary is available (``--rept PATH`` or on
  PATH), the extracted code must also pass ``rept check``.
* ``qa`` prompts: the reply must contain at least one ``expect_any`` answer.

Backends:

* ``hf`` (Colab T4): loads the base model (default Qwen/Qwen2.5-1.5B-Instruct)
  plus the LoRA adapter (default arielsamael/cios-reptilian-lora) with
  transformers + peft, greedy decoding. The Hugging Face token is read from
  the ``HF_TOKEN`` environment variable only; it is never printed, logged or
  written to the report.
* ``fixture``: replies come from a JSON file ``{prompt_id: reply}``; used by
  the offline tests and to re-score saved outputs.

Output: a JSON report (per-prompt pass/fail with reasons, totals) and a
short markdown summary suitable for the collab board.

No network or GPU is needed for the ``fixture`` backend or the tests.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_PROMPTS = HERE / "reptilian_prompts.jsonl"
DEFAULT_BASE = "Qwen/Qwen2.5-1.5B-Instruct"
DEFAULT_ADAPTER = "arielsamael/cios-reptilian-lora"
SYSTEM = "You are a Reptilian programming language assistant. Answer concisely."
FENCE = re.compile(r"```[a-zA-Z0-9_-]*\n(.*?)```", re.DOTALL)


def load_prompts(path: Path) -> list[dict]:
    prompts, seen = [], set()
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            p = json.loads(line)
            for key in ("id", "kind", "prompt"):
                if key not in p:
                    raise ValueError(f"{path}:{n}: missing {key!r}")
            if p["kind"] not in ("codegen", "qa"):
                raise ValueError(f"{path}:{n}: unknown kind {p['kind']!r}")
            if p["id"] in seen:
                raise ValueError(f"{path}:{n}: duplicate id {p['id']!r}")
            if p["kind"] == "codegen" and not p.get("must_contain"):
                raise ValueError(f"{path}:{n}: codegen prompt needs must_contain")
            if p["kind"] == "qa" and not p.get("expect_any"):
                raise ValueError(f"{path}:{n}: qa prompt needs expect_any")
            seen.add(p["id"])
            prompts.append(p)
    return prompts


def extract_code(reply: str) -> str:
    """Code inside the first fenced block, else the whole reply."""
    m = FENCE.search(reply or "")
    return (m.group(1) if m else (reply or "")).strip()


def rept_check(code: str, rept: str | None, timeout: int = 30) -> tuple[bool | None, str]:
    """Run `rept check` on code. Returns (None, reason) when no binary is available."""
    if not rept:
        return None, "rept not available"
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "answer.rep"
        src.write_text(code + "\n", encoding="utf-8")
        try:
            r = subprocess.run([rept, "check", str(src)], capture_output=True, text=True, timeout=timeout, check=False)
        except (OSError, subprocess.TimeoutExpired) as e:
            return False, f"rept check error: {type(e).__name__}"
        msg = (r.stderr or r.stdout or "").strip().splitlines()
        return r.returncode == 0, (msg[-1] if msg else f"rc={r.returncode}")[:200]


def score(prompt: dict, reply: str, rept: str | None = None) -> dict:
    reasons = []
    text = reply or ""
    if not text.strip():
        return {"id": prompt["id"], "kind": prompt["kind"], "pass": False, "reasons": ["empty reply"]}
    if prompt["kind"] == "codegen":
        code = extract_code(text)
        for marker in prompt.get("must_contain", []):
            if marker not in code:
                reasons.append(f"missing {marker!r}")
        for marker in prompt.get("must_not_contain", []):
            if marker in code:
                reasons.append(f"contains forbidden {marker!r}")
        ok, why = rept_check(code, rept)
        if ok is False:
            reasons.append(f"rept check failed: {why}")
        result = {"id": prompt["id"], "kind": "codegen", "pass": not reasons, "reasons": reasons,
                  "rept_check": ok}
    else:
        low = text.lower()
        hit = [a for a in prompt["expect_any"] if a.lower() in low]
        if not hit:
            reasons.append("none of " + ", ".join(repr(a) for a in prompt["expect_any"]))
        result = {"id": prompt["id"], "kind": "qa", "pass": bool(hit), "reasons": reasons}
    return result


def summarize(results: list[dict], meta: dict) -> dict:
    by_kind = {}
    for r in results:
        k = by_kind.setdefault(r["kind"], {"pass": 0, "total": 0})
        k["total"] += 1
        k["pass"] += int(r["pass"])
    passed = sum(int(r["pass"]) for r in results)
    return {"meta": meta, "passed": passed, "total": len(results),
            "pass_rate": round(passed / len(results), 4) if results else 0.0,
            "by_kind": by_kind, "results": results}


def to_markdown(report: dict) -> str:
    m = report["meta"]
    lines = [f"# Reptilian LoRA eval - {m.get('when', '')}",
             f"Adapter `{m.get('adapter', '')}` on `{m.get('base', '')}` (backend {m.get('backend', '')}).",
             f"**{report['passed']}/{report['total']} passed** ({report['pass_rate'] * 100:.0f}%).", ""]
    for kind, k in sorted(report["by_kind"].items()):
        lines.append(f"- {kind}: {k['pass']}/{k['total']}")
    lines.append("")
    for r in report["results"]:
        mark = "PASS" if r["pass"] else "FAIL"
        why = "" if r["pass"] else " - " + "; ".join(r["reasons"])
        lines.append(f"- {mark} `{r['id']}`{why}")
    return "\n".join(lines) + "\n"


class FixtureBackend:
    def __init__(self, path: Path):
        with open(path, encoding="utf-8") as fh:
            self.replies = json.load(fh)

    def generate(self, prompt: dict) -> str:
        return self.replies.get(prompt["id"], "")


class HFBackend:  # pragma: no cover - needs a GPU runtime (Colab T4)
    def __init__(self, base: str, adapter: str, max_new_tokens: int = 256):
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer
        token = os.environ.get("HF_TOKEN") or None  # never printed
        self.tok = AutoTokenizer.from_pretrained(base, token=token)
        model = AutoModelForCausalLM.from_pretrained(
            base, token=token, torch_dtype=torch.float16, device_map="auto")
        self.model = PeftModel.from_pretrained(model, adapter, token=token)
        self.model.eval()
        self.max_new_tokens = max_new_tokens
        self.torch = torch

    def generate(self, prompt: dict) -> str:
        msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt["prompt"]}]
        ids = self.tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt").to(self.model.device)
        with self.torch.no_grad():
            out = self.model.generate(ids, max_new_tokens=self.max_new_tokens, do_sample=False)
        return self.tok.decode(out[0][ids.shape[-1]:], skip_special_tokens=True)


def run(prompts: list[dict], backend, rept: str | None, meta: dict) -> dict:
    results = []
    for p in prompts:
        try:
            reply = backend.generate(p)
        except Exception as e:  # noqa: BLE001 - one bad generation must not stop the run
            reply = ""
            meta.setdefault("errors", []).append(f"{p['id']}: {type(e).__name__}")
        r = score(p, reply, rept)
        r["reply_chars"] = len(reply or "")
        results.append(r)
    return summarize(results, meta)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--backend", choices=("hf", "fixture"), required=True)
    ap.add_argument("--fixture", type=Path, help="JSON {prompt_id: reply} for --backend fixture")
    ap.add_argument("--prompts", type=Path, default=DEFAULT_PROMPTS)
    ap.add_argument("--base", default=DEFAULT_BASE)
    ap.add_argument("--adapter", default=DEFAULT_ADAPTER)
    ap.add_argument("--rept", default=shutil.which("rept"), help="rept binary for `rept check` (optional)")
    ap.add_argument("--out", type=Path, default=Path("reptilian-lora-eval.json"))
    ap.add_argument("--md", type=Path, help="also write a markdown summary here")
    ap.add_argument("--min-pass-rate", type=float, default=None, help="exit 1 below this rate")
    a = ap.parse_args(argv)

    prompts = load_prompts(a.prompts)
    if a.backend == "fixture":
        if not a.fixture:
            ap.error("--fixture is required with --backend fixture")
        backend = FixtureBackend(a.fixture)
    else:
        backend = HFBackend(a.base, a.adapter)
    meta = {"when": time.strftime("%Y-%m-%d %H:%M %Z"), "backend": a.backend, "base": a.base,
            "adapter": a.adapter, "prompts": str(a.prompts), "rept": bool(a.rept)}
    report = run(prompts, backend, a.rept, meta)
    a.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    if a.md:
        a.md.write_text(to_markdown(report), encoding="utf-8")
    print(f"reptilian lora eval: {report['passed']}/{report['total']} passed")
    if a.min_pass_rate is not None and report["pass_rate"] < a.min_pass_rate:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
