"""Skynet stdlib module: ai (v0.1.1).

Optional helper to call an on-demand local LLM CLI. See STDLIB_AI.md.

Import with:

    import "ai";
    let reply = unwrap(ai.gen("Write a hello-world function"));

`ai.gen(prompt)` shells out to the on-demand CLI at ~/cios/bin/llm (or
SKYNET_LLM_BIN). The model is started for that prompt only and then
exits. It does not run as a resident server.

The call stays inside the same sandbox rules as `fs`: credential-like
paths are not read, the child process gets a reduced environment (no
AWS, GitHub, or rclone tokens), and the prompt must be a string under
the size cap.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from skynet.env import Binding, Env
from skynet.errors import SkynetError
from skynet.values import Builtin, Module, Result, type_name

DEFAULT_LLM_BIN = Path.home() / "cios" / "bin" / "llm"
DEFAULT_TIMEOUT = 180
MAX_PROMPT_CHARS = 16 * 1024
MAX_OUTPUT_CHARS = 32 * 1024

# Do not leak tokens or keys into the child.
_BLOCKED_ENV_PREFIXES = (
    "AWS_",
    "GH_",
    "GITHUB_",
    "RCLONE_",
    "KRAKEN_",
    "SSH_",
    "OPENAI_",
    "ANTHROPIC_",
    "HF_",
)
_BLOCKED_ENV_EXACT = {
    "AWS_SECRET_ACCESS_KEY",
    "AWS_ACCESS_KEY_ID",
    "AWS_SESSION_TOKEN",
    "GITHUB_TOKEN",
    "GH_TOKEN",
    "CIOS_EC2_GITHUB_TOKEN",
}


def llm_bin() -> Path:
    raw = os.environ.get("SKYNET_LLM_BIN")
    path = Path(raw).expanduser() if raw else DEFAULT_LLM_BIN
    return path


def make_ai_module() -> Module:
    env = Env()
    module = Module("ai", env)

    def define(name: str, fn) -> None:
        env.bindings[name] = Binding(Builtin(name, fn), False)

    def sky_bin(args: list) -> object:
        _arity("bin", args, 0)
        return Result(True, str(llm_bin()))

    def sky_gen(args: list) -> object:
        if len(args) not in (1, 2):
            raise SkynetError(f"gen() expected 1 or 2 arguments, got {len(args)}")
        if type(args[0]) is not str:
            raise SkynetError(f"gen() expected str, got {type_name(args[0])}")
        prompt = args[0]
        n_predict = None
        if len(args) == 2:
            if type(args[1]) is not int:
                raise SkynetError(f"gen() token limit must be int, got {type_name(args[1])}")
            if args[1] <= 0:
                return Result(False, "token limit must be positive")
            n_predict = min(args[1], 4096)
        if prompt == "":
            return Result(False, "empty prompt")
        if len(prompt) > MAX_PROMPT_CHARS:
            return Result(False, f"prompt exceeds {MAX_PROMPT_CHARS} characters")

        binary = llm_bin()
        if not binary.is_file() or not os.access(binary, os.X_OK):
            return Result(False, f"llm binary not found or not executable: {binary}")

        cmd = [str(binary)]
        if n_predict is not None:
            cmd.extend(["-n", str(n_predict)])
        # Prompt via stdin so it is not visible in `ps`.
        timeout = _timeout()
        try:
            completed = subprocess.run(
                cmd,
                input=prompt,
                text=True,
                capture_output=True,
                timeout=timeout,
                env=_child_env(),
                check=False,
            )
        except subprocess.TimeoutExpired:
            return Result(False, f"llm timed out after {timeout}s")
        except OSError as exc:
            return Result(False, exc.strerror or str(exc))

        if completed.returncode != 0:
            err = (completed.stderr or completed.stdout or "llm exited with an error").strip()
            if len(err) > 500:
                err = err[-500:]
            return Result(False, err or f"llm exited {completed.returncode}")

        text = completed.stdout or ""
        if text.endswith("\n"):
            text = text[:-1]
        if len(text) > MAX_OUTPUT_CHARS:
            text = text[:MAX_OUTPUT_CHARS]
        return Result(True, text)

    define("bin", sky_bin)
    define("gen", sky_gen)
    return module


def _arity(name: str, args: list, expected: int) -> None:
    if len(args) != expected:
        word = "argument" if expected == 1 else "arguments"
        raise SkynetError(f"{name}() expected {expected} {word}, got {len(args)}")


def _timeout() -> int:
    raw = os.environ.get("SKYNET_LLM_TIMEOUT", str(DEFAULT_TIMEOUT))
    try:
        value = int(raw)
    except ValueError:
        return DEFAULT_TIMEOUT
    return max(1, min(value, 600))


def _child_env() -> dict[str, str]:
    allowed = {}
    for key, value in os.environ.items():
        if key in _BLOCKED_ENV_EXACT:
            continue
        if any(key.startswith(prefix) for prefix in _BLOCKED_ENV_PREFIXES):
            continue
        # Keep a small, safe set plus CIOS_LLM_* so the CLI can find the model.
        if key in {
            "PATH",
            "HOME",
            "USER",
            "LOGNAME",
            "LANG",
            "LC_ALL",
            "TZ",
            "TERM",
            "TMPDIR",
            "LD_LIBRARY_PATH",
        } or key.startswith("CIOS_LLM") or key.startswith("CIOS_LLAMA") or key.startswith("SKYNET_LLM"):
            allowed[key] = value
    # Always pass the configured binary's directory context.
    allowed.setdefault("PATH", "/usr/bin:/bin")
    allowed.setdefault("HOME", str(Path.home()))
    return allowed
