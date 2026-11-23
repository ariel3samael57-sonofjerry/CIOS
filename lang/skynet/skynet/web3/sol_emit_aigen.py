"""Solidity generation through the Skynet ai.gen loop (stdlib only).

This module is the generator core for AI-written Solidity: it builds a
generation prompt from a contract spec, passes it to a caller-supplied
generation function, then reviews the output before it may be used. The
generation function is normally the ai.gen loop (Skynet `ai.gen(prompt)`,
which shells out to the on-demand llm CLI); it is injected so tests can
use a canned reply and the module never starts a model on its own.

Review is mandatory: structural validation (SPDX, pragma, contract name,
balanced delimiters, no placeholders) plus the shared pattern linter.
Output that fails review raises GenerationError. Nothing here compiles,
deploys, or signs: no keys, no deploy, review before any compile.

Host-side wiring with the llm CLI directly:

    import subprocess

    def llm_gen(prompt):
        proc = subprocess.run(
            ["/home/ec2-user/cios/bin/llm", "-n", "1024"],
            input=prompt, text=True, capture_output=True, timeout=600)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip())
        return proc.stdout

    result = generate(spec, llm_gen)
"""

from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, NamedTuple, Optional

from skynet.web3.pattern_lint import Finding, lint_source

_CONTRACT_RE = re.compile(r"\bcontract\s+(\w+)\b")
_FENCE_RE = re.compile(r"```(?:solidity|sol)?\s*\n(.*?)\n?```", re.S)


class GenerationError(Exception):
    """Raised when AI output fails review (issues listed in .issues)."""

    def __init__(self, message: str, issues: Optional[List[str]] = None):
        super().__init__(message)
        self.issues = issues or [message]


class GenerationResult(NamedTuple):
    source: str
    prompt: str
    lint: List[Finding]


def _format_params(params) -> str:
    if not params:
        return ""
    if isinstance(params, str):
        return params
    parts = []
    for p in params:
        if isinstance(p, (list, tuple)):
            parts.append(" ".join(str(x) for x in p))
        else:
            parts.append(str(p))
    return ", ".join(parts)


def build_prompt(spec: Dict[str, Any]) -> str:
    """Build the ai.gen prompt for a contract spec.

    spec keys: name (required), description (optional), state_vars
    (list of {type, name}), functions (list of {name, params, returns,
    visibility}). Params/returns may be strings or (type, name) pairs.
    """
    name = spec.get("name") or "Contract"
    lines = [
        "Write a complete Solidity contract named %s." % name,
        "Rules: start with // SPDX-License-Identifier: MIT, then pragma solidity ^0.8.0;",
        "implement every function fully (no TODO placeholders, no empty bodies);",
        "use msg.sender for authorization (never tx.origin);",
        "check the return value of every low-level call;",
        "output only the Solidity code, no explanations.",
    ]
    if spec.get("description"):
        lines.append("Description: %s" % spec["description"])
    state_vars = spec.get("state_vars") or []
    if state_vars:
        lines.append("State variables:")
        for var in state_vars:
            lines.append("- %s %s" % (var.get("type", "uint256"), var.get("name", "value")))
    functions = spec.get("functions") or []
    if functions:
        lines.append("Functions:")
        for func in functions:
            sig = "%s(%s)" % (func.get("name", "unnamed"), _format_params(func.get("params")))
            returns = _format_params(func.get("returns"))
            if returns:
                sig += " returns (%s)" % returns
            lines.append("- %s %s" % (sig, func.get("visibility", "public")))
    return "\n".join(lines) + "\n"


def extract_solidity(text: str) -> str:
    """Pull the Solidity code out of model output (fences/prose tolerated)."""
    match = _FENCE_RE.search(text or "")
    if match:
        return match.group(1).strip() + "\n"
    start = None
    for marker in ("// SPDX-License-Identifier", "pragma solidity", "contract "):
        pos = (text or "").find(marker)
        if pos != -1:
            start = pos if start is None else min(start, pos)
    if start is None:
        return (text or "").strip() + "\n"
    return text[start:].strip() + "\n"


def _balanced(source: str) -> List[str]:
    issues = []
    for opener, closer, name in (("{", "}", "braces"), ("(", ")", "parentheses"), ("[", "]", "brackets")):
        if source.count(opener) != source.count(closer):
            issues.append("unbalanced %s (%d %s vs %d %s)"
                          % (name, source.count(opener), opener, source.count(closer), closer))
    return issues


def validate_output(source: str, spec: Dict[str, Any]) -> List[str]:
    """Structural checks; returns a list of issues (empty = valid)."""
    if not (source or "").strip():
        return ["empty output"]
    issues = []
    if "SPDX-License-Identifier" not in source:
        issues.append("missing SPDX-License-Identifier")
    if not re.search(r"^\s*pragma\s+solidity\b", source, re.M):
        issues.append("missing pragma solidity")
    expected = (spec or {}).get("name")
    found = _CONTRACT_RE.search(source)
    if expected:
        if not found:
            issues.append("no contract declaration found")
        elif found.group(1) != expected:
            issues.append("contract name is %s, expected %s" % (found.group(1), expected))
    elif not found:
        issues.append("no contract declaration found")
    issues.extend(_balanced(source))
    if re.search(r"\b(TODO|FIXME|XXX)\b", source):
        issues.append("placeholder marker (TODO/FIXME/XXX) left in output")
    return issues


def generate(spec: Dict[str, Any], gen_fn: Callable[[str], str]) -> GenerationResult:
    """Generate + review a contract. Raises GenerationError on review failure."""
    if not callable(gen_fn):
        raise ValueError("gen_fn is required (a callable taking the prompt and returning model text)")
    prompt = build_prompt(spec)
    try:
        reply = gen_fn(prompt)
    except GenerationError:
        raise
    except Exception as exc:
        raise GenerationError("generation failed: %s" % (exc,))
    source = extract_solidity(reply or "")
    issues = validate_output(source, spec)
    if issues:
        raise GenerationError("generated output failed review", issues)
    findings = lint_source(source)
    highs = [f for f in findings if f.severity == "high"]
    if highs:
        raise GenerationError(
            "generated output failed review: high-severity linter hits",
            ["<generated>:%d [%s] %s" % (f.line, f.rule, f.message) for f in highs])
    return GenerationResult(source=source, prompt=prompt, lint=findings)
