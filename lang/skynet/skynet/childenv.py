"""Reduced environment for child processes spawned by Skynet stdlibs.

Both `ai.gen` and `proc.run` shell out. A Skynet program may be AI-written,
so a child must never inherit cloud, exchange, or VCS tokens from the
parent process: the child gets a small allowlist (PATH, HOME, locale,
terminal) plus caller-requested prefixes, and everything else is dropped.
Blocked names win over the allowlist, so a caller cannot accidentally
re-admit a token prefix.
"""

from __future__ import annotations

import os
from pathlib import Path

# Do not leak tokens or keys into the child.
BLOCKED_ENV_PREFIXES = (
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
BLOCKED_ENV_EXACT = {
    "AWS_SECRET_ACCESS_KEY",
    "AWS_ACCESS_KEY_ID",
    "AWS_SESSION_TOKEN",
    "GITHUB_TOKEN",
    "GH_TOKEN",
    "CIOS_EC2_GITHUB_TOKEN",
}

_BASE_ALLOWED = {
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
}


def child_env(
    allow_prefixes: tuple[str, ...] = (),
    allow_exact: frozenset[str] = frozenset(),
) -> dict[str, str]:
    """Build the reduced environment for a child process.

    `allow_prefixes` admits extra variable families (for example the
    `CIOS_LLM_*` variables the llm CLI needs) on top of the base allowlist,
    and `allow_exact` admits single variables by name (for example the
    `CIOS_MODEL_USAGE` config the cios-model CLI reads).
    """
    allowed: dict[str, str] = {}
    for key, value in os.environ.items():
        if key in BLOCKED_ENV_EXACT:
            continue
        if any(key.startswith(prefix) for prefix in BLOCKED_ENV_PREFIXES):
            continue
        if (
            key in _BASE_ALLOWED
            or key in allow_exact
            or any(key.startswith(prefix) for prefix in allow_prefixes)
        ):
            allowed[key] = value
    allowed.setdefault("PATH", "/usr/bin:/bin")
    allowed.setdefault("HOME", str(Path.home()))
    return allowed
