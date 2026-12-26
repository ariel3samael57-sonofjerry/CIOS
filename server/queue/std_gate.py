#!/usr/bin/env python3
"""CIOS standards gate -- enforcement items 4, 5 and 7 (STANDARDS.md sec. 5, 6, 9, 16).

Three checks, one module, so the merge path can call them without editing
this file's callers:

* ``scan_secrets(files)``        -- item 4: secret-pattern scan; a hit blocks.
* ``run_static_analysis(files)`` -- item 5: ruff (Python) / cppcheck+MISRA (C) /
  clippy (Rust); a NEW violation blocks, pre-existing ones live in the
  baseline (``static-baseline.json``) and must trend to zero.
* ``measure_coverage(files_or_suite)`` -- item 7: coverage for the affected
  suite(s); Tier 1 floor 90%, Tier 2 floor 80%. Never invents a number: if
  no coverage tooling exists for a suite the result is ``unmeasured``.

SAFETY: this module NEVER prints a found secret value. Findings carry only
the file path, the line number and the pattern name. It never touches keys,
``.env`` files, PaperGuard, the live/paper switch, POLICY.md or any guard.
It only reads the files it is given and runs read-only analysis tools plus
the project's own test suites (which the host gate already runs).

Wiring: see ``std_gate-WIRING.md`` next to this file. The coordinator wires
these three functions into ``worker.py`` ``host_gate()``; this module must
not be imported by ``worker.py`` until that wiring lands, so it is safe to
develop standalone.

Usage (standalone, from /root/cios/queue):
    python3 std_gate.py secrets <file ...>          # exit 1 on a hit
    python3 std_gate.py static <file ...>           # exit 1 on a NEW violation
    python3 std_gate.py static --regen-baseline <file ...>
    python3 std_gate.py coverage skynet|botlib|reptilian|seal|kernel
    python3 std_gate.py coverage <file ...>         # affected suite(s)
    python3 std_gate.py selftest                    # scanner + gate smoke test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# ---------------------------------------------------------------- paths
QUEUE_DIR = Path(__file__).resolve().parent
CIOS_ROOT = QUEUE_DIR.parent
# The repo checkout the host gate builds/tests (worker.py WORK).
WORK = CIOS_ROOT / "queue" / "work" / "CIOS"
BASELINE_PATH = QUEUE_DIR / "static-baseline.json"
SKYNET_VENV_PY = CIOS_ROOT / "skynet" / ".venv" / "bin" / "python"

TIER_FLOOR = {1: 90.0, 2: 80.0, 3: None}  # STANDARDS.md 5.2

# Paths (substring match, relative to WORK or CIOS_ROOT) that are Tier 1
# per STANDARDS.md section 1. Anything else language/bot is Tier 2; docs
# and reports are Tier 3.
TIER1_MARKERS = (
    "queue/worker.py", "queue/policy_guard.py", "queue/pr_hold.py",
    "queue/routing.py", "queue/cq.py", "queue/manual-host-gate.py",
    "queue/std_gate.py", "queue/scheduler", "queue/scheduler.py",
    "server/queue/worker.py", "server/queue/policy_guard.py",
    "krakenbot/paper", "PaperGuard", "policy_guard",
    "POLICY.md", "STANDARDS.md",
)
TIER3_MARKERS = (
    ".md", "docs/", "README", "CHANGELOG", "out/", "research-queue/",
    "knowledge/", "workspace/",
)


def tier_for_file(path) -> int:
    """Criticality tier (STANDARDS.md section 1) for a file path."""
    p = str(path).replace(os.sep, "/")
    if any(m in p for m in TIER1_MARKERS):
        return 1
    if any(m in p for m in TIER3_MARKERS):
        return 3
    return 2


def _rel(path, root=None):
    """Path relative to WORK/CIOS_ROOT for display, else as given."""
    p = Path(path)
    for base in (WORK, CIOS_ROOT, Path.cwd()):
        try:
            return str(p.resolve().relative_to(base.resolve()))
        except Exception:
            continue
    return str(p)


# ================================================================ item 4
# Secret scan. NEVER include a matched value in any output: findings carry
# file + line + pattern name only.
# ------------------------------------------------------------------

# Values that look like secrets but are placeholders / test fixtures.
# A value is a placeholder if its lowercase form equals one of these, or
# contains one of these substrings.
PLACEHOLDER_SUBSTRINGS = (
    "your_", "example", "placeholder", "changeme", "change_me", "dummy",
    "fake", "test", "sample", "xxx", "todo", "redacted", "<", "${", "none",
)
PLACEHOLDER_VALUES = {"", "null", "none", "undefined", "0", "password"}

# (pattern name, compiled regex, what it catches)
# NOTE on self-reference: these regexes are pattern *definitions*. The PEM
# pattern requires the literal "-----BEGIN ... PRIVATE KEY-----" armour, so
# a line that merely *names* the pattern (e.g. "BEGIN [A-Z ]*PRIVATE KEY"
# in a regex) does not match. The entropy check skips strings containing
# regex metacharacters, so the patterns below do not trip it either.
SECRET_PATTERNS = [
    ("github_token",
     re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{20,}"),
     "GitHub personal / OAuth / app token"),
    ("github_fine_grained_token",
     re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
     "GitHub fine-grained personal access token"),
    ("xai_key",
     re.compile(r"\bxai-[A-Za-z0-9]{20,}"),
     "xAI API key"),
    ("openai_key",
     re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}"),
     "OpenAI / Anthropic-style sk- API key"),
    ("google_api_key",
     re.compile(r"\bAIza[0-9A-Za-z_-]{35}"),
     "Google API key"),
    ("aws_access_key",
     re.compile(r"\bAKIA[0-9A-Z]{16}"),
     "AWS access key id"),
    ("slack_token",
     re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
     "Slack token"),
    ("private_key_pem",
     re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----"),
     "PEM private key block"),
    ("bearer_token",
     re.compile(r"(?i)Bearer\s+[A-Za-z0-9._~+/-]{20,}"),
     "Authorization: Bearer token with a real-looking value"),
    # Quoted assignment: api_key = "...." / password: '....' etc.
    ("secret_assignment",
     re.compile(
         r"(?i)\b(api[_-]?key|api[_-]?secret|secret[_-]?key|access[_-]?token"
         r"|auth[_-]?token|client[_-]?secret|password|passwd|pwd"
         r"|private[_-]?key|seed[_-]?phrase|mnemonic)\s*[:=]\s*"
         r"""["'][^"'\n]{8,}["']"""),
     "Secret-named variable assigned a quoted literal"),
    # Unquoted assignment (shell / .env style).
    ("secret_env_assignment",
     re.compile(
         r"(?i)\b(api[_-]?key|api[_-]?secret|secret[_-]?key|access[_-]?token"
         r"|auth[_-]?token|client[_-]?secret|password|passwd"
         r"|private[_-]?key)\s*=\s*[^\"'\s()${][^\"'\s()]{7,}\s*$"),
     "Secret-named variable assigned an unquoted literal"),
]

# Filename rules: a file that IS a secret store blocks the merge outright.
SECRET_FILENAMES = [
    ("env_file", lambda n: n == ".env" or n.endswith("/.env"),
     ".env file (real secrets file, not .env.example)"),
    ("private_key_file",
     lambda n: n.endswith((".pem", ".key", ".p12", ".pfx")) or
     re.search(r"(^|/)(id_rsa|id_dsa|id_ecdsa|id_ed25519)$", n) is not None,
     "Private key file"),
]

SKIP_EXTENSIONS = {
    ".pyc", ".pyo", ".o", ".a", ".so", ".dylib", ".zip", ".gz", ".xz",
    ".bz2", ".tar", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf",
    ".woff", ".woff2", ".ttf", ".mp3", ".mp4", ".bin", ".dat", ".db",
    ".sqlite", ".wasm",
}
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules",
             ".cargo", "target"}
# Lockfiles hold integrity hashes by design; the entropy check must not
# flag them (they are hashes, not secrets).
LOCKFILE_NAMES = {"package-lock.json", "Cargo.lock", "yarn.lock",
                  "pnpm-lock.yaml", "poetry.lock", "Pipfile.lock",
                  "composer.lock"}
MAX_SCAN_BYTES = 2 * 1024 * 1024


def _is_placeholder(value: str) -> bool:
    v = value.strip().strip("\"'").lower()
    if v in PLACEHOLDER_VALUES:
        return True
    return any(s in v for s in PLACEHOLDER_SUBSTRINGS)


def _shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1
    n = len(s)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


# Regex metacharacters: a real credential token never contains these, but a
# regex *definition* of a secret pattern does. Skipping them keeps the
# entropy check from flagging pattern definitions (including this file).
_REGEX_META = set("[](){}|\\?*+^$")


def _entropy_findings(line: str, lineno: int):
    """High-entropy quoted strings (STANDARDS.md 9.2).

    Flags strings >= 32 chars, entropy >= 4.6, base64/hex-ish charset, no
    spaces, no regex metacharacters, not a URL. Tuned so the current clean
    tree passes (verified in selftest / tree scan): base58-alphabet
    constants (``alphabet`` / ``b58_chars``) and lockfile hashes are not
    secrets and are skipped.
    """
    if re.search(r"(?i)(alphabet|charset|b58[_-]?chars)[^=\n]{0,12}=",
                 line):
        return []
    out = []
    for m in re.finditer(r"""["']([^"'\n]{32,128})["']""", line):
        s = m.group(1)
        if any(c in _REGEX_META for c in s) or " " in s:
            continue
        if s.startswith(("http://", "https://", "ftp://", "/")):
            continue
        if re.fullmatch(r"[0-9a-fA-F]+", s):  # hex digest (sha etc.)
            continue
        if not re.fullmatch(r"[A-Za-z0-9._~+/-]+={0,2}", s):
            continue
        if _shannon_entropy(s) >= 4.6:
            out.append({"line": lineno, "pattern": "high_entropy_string"})
    return out


def scan_secrets(files, root=None):
    """Scan files for secret patterns (enforcement item 4).

    ``files``: iterable of paths (absolute or relative to ``root``/WORK).
    Returns dict: ok, status ("pass"/"fail"), findings (file/line/pattern
    only -- NEVER a value), files_scanned, files_skipped, report (str).
    A single finding blocks the merge.
    """
    root = Path(root) if root else WORK
    findings, scanned, skipped = [], [], []
    for f in files or []:
        p = Path(f)
        if not p.is_absolute():
            p = (root / p) if (root / p).exists() else (CIOS_ROOT / p)
        rel = _rel(p)
        if any(part in SKIP_DIRS for part in p.parts):
            skipped.append((rel, "skipped-dir"))
            continue
        if p.suffix.lower() in SKIP_EXTENSIONS:
            skipped.append((rel, "skipped-binary-ext"))
            continue
        if p.name == ".env.example":
            skipped.append((rel, "env-example"))
            continue
        if p.name in LOCKFILE_NAMES:
            skipped.append((rel, "lockfile-hashes"))
            continue
        if not p.is_file():
            skipped.append((rel, "not-a-file"))
            continue
        if p.stat().st_size > MAX_SCAN_BYTES:
            skipped.append((rel, "too-large"))
            continue
        # Filename rules first (a secret store is a finding by itself).
        for name, test, _desc in SECRET_FILENAMES:
            if test(rel) or test(p.name):
                findings.append({"file": rel, "line": 0, "pattern": name})
        try:
            data = p.read_bytes()
        except OSError:
            skipped.append((rel, "unreadable"))
            continue
        if b"\x00" in data[:8192]:
            skipped.append((rel, "binary"))
            continue
        text = data.decode("utf-8", errors="replace")
        scanned.append(rel)
        all_lines = text.splitlines()
        for lineno, line in enumerate(all_lines, 1):
            for name, rx, _desc in SECRET_PATTERNS:
                m = rx.search(line)
                if not m:
                    continue
                if name in ("github_token", "github_fine_grained_token",
                            "xai_key", "openai_key", "google_api_key",
                            "aws_access_key", "slack_token"):
                    # Documented example values (e.g. AWS's own
                    # AKIAIOSFODNN7EXAMPLE) are not secrets.
                    if "example" in m.group(0).lower():
                        continue
                if name == "private_key_pem":
                    # A bare header with no key body is a pattern definition
                    # or a test fixture, not a key: require base64 body on
                    # the rest of this line or the next line.
                    after = line[m.end():]
                    nxt = all_lines[lineno] if lineno < len(all_lines) else ""
                    if not re.search(r"[A-Za-z0-9+/=]{20,}",
                                     after + "\n" + nxt):
                        continue
                if name in ("secret_assignment", "secret_env_assignment"):
                    # The assigned value must not be a placeholder.
                    val = m.group(0)
                    val = re.split(r"[:=]", val, maxsplit=1)[-1]
                    if _is_placeholder(val):
                        continue
                    if name == "secret_env_assignment":
                        v = val.strip().strip("\"'")
                        # A bare identifier / dotted path is a variable
                        # reference (e.g. self.api_secret = api_secret),
                        # not a literal secret; "..." is a doc ellipsis.
                        if "..." in v or re.fullmatch(
                                r"[A-Za-z_][A-Za-z0-9_.]*", v):
                            continue
                if name == "bearer_token":
                    val = m.group(0).split(None, 1)[-1]
                    if _is_placeholder(val):
                        continue
                findings.append({"file": rel, "line": lineno,
                                 "pattern": name})
            findings.extend(
                {"file": rel, **f} for f in _entropy_findings(line, lineno))
    # De-duplicate (same file/line/pattern twice).
    seen, uniq = set(), []
    for f in findings:
        key = (f["file"], f["line"], f["pattern"])
        if key not in seen:
            seen.add(key)
            uniq.append(f)
    ok = not uniq
    by_pattern = {}
    for f in uniq:
        by_pattern[f["pattern"]] = by_pattern.get(f["pattern"], 0) + 1
    lines = [
        "secret scan: %s (%d file(s) scanned, %d finding(s))" % (
            "PASS" if ok else "FAIL", len(scanned), len(uniq)),
    ]
    for f in uniq:
        lines.append("  BLOCKED %s:%s pattern=%s" % (
            f["file"], f["line"] or "?", f["pattern"]))
    if by_pattern:
        lines.append("  by pattern: " + ", ".join(
            "%s=%d" % kv for kv in sorted(by_pattern.items())))
    return {"ok": ok, "status": "pass" if ok else "fail",
            "findings": uniq, "files_scanned": scanned,
            "files_skipped": skipped,
            "report": "\n".join(lines)}

# ================================================================ item 5
# Static analysis. Ruff (Python), cppcheck + MISRA addon (C), clippy (Rust).
# A NEW violation blocks; pre-existing ones live in static-baseline.json.
# ------------------------------------------------------------------

RUFF_SELECT = "E4,E7,E9,F,I,N,UP,B,S,W"  # see CODING-STANDARDS.md sec. 3
RUFF_BIN = "ruff"
CPPCHECK_BIN = "cppcheck"
CARGO_BIN = os.environ.get("CARGO_BIN") or "cargo"


def _tool_version(cmd):
    try:
        r = subprocess.run([cmd, "--version"], capture_output=True,
                           text=True, timeout=30)
        out = (r.stdout or r.stderr or "").strip().splitlines()
        return out[0].strip() if out else "unknown"
    except Exception:
        return "NOT INSTALLED"


def _run(cmd, cwd=None, timeout=600):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout)
        return r.returncode, r.stdout or "", r.stderr or ""
    except subprocess.TimeoutExpired:
        return -1, "", "TIMEOUT after %ss: %s" % (timeout, " ".join(cmd))
    except FileNotFoundError:
        return -2, "", "NOT INSTALLED: %s" % cmd[0]


def _fingerprint(tool, relfile, rule, message):
    norm = re.sub(r"\s+", " ", (message or "").strip())
    h = hashlib.sha256(
        ("%s|%s|%s|%s" % (tool, relfile, rule, norm)).encode()).hexdigest()[:16]
    return "%s|%s|%s|%s" % (tool, relfile, rule, h)


def load_baseline(path=None):
    """Baseline set of fingerprints (pre-existing violations)."""
    p = Path(path) if path else BASELINE_PATH
    try:
        data = json.loads(p.read_text())
        return set(data.get("entries", [])), data
    except Exception:
        return set(), {}


def save_baseline(entries, tool_versions, path=None):
    p = Path(path) if path else BASELINE_PATH
    data = {
        "version": 1,
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S-ET"),
        "note": ("Pre-existing static-analysis violations (STANDARDS.md 6.3). "
                 "No NEW violation is ever added here; this file only shrinks "
                 "toward zero. Regenerate only with an explicit "
                 "std_gate.py static --regen-baseline run."),
        "tool_versions": tool_versions,
        "entries": sorted(entries),
    }
    p.write_text(json.dumps(data, indent=2) + "\n")
    return p


def _ruff(files, root):
    """Ruff on Python files. Returns (violations, tool_status)."""
    py = [str(f) for f in files if str(f).endswith(".py")]
    if not py:
        return [], "no-python-files"
    if not _which(RUFF_BIN):
        return [], "tool-missing: ruff not installed"
    rc, out, err = _run(
        [RUFF_BIN, "check", "--select", RUFF_SELECT,
         # S101 (assert) is allowed in tests (CODING-STANDARDS.md 3.2).
         "--per-file-ignores", "test_*.py:S101",
         "--per-file-ignores", "tests/**:S101",
         "--per-file-ignores", "conftest.py:S101",
         "--output-format", "json"] + py, cwd=str(root), timeout=300)
    if rc == -2:
        return [], "tool-missing: ruff not installed"
    try:
        items = json.loads(out) if out.strip() else []
    except json.JSONDecodeError:
        return [], "tool-error: ruff output unparsable: %s" % (err[:300] or out[:300])
    violations = []
    for it in items:
        rel = _rel(it.get("filename", "?"), root)
        rule = it.get("code", "?")
        msg = it.get("message", "")
        loc = it.get("location", {}) or {}
        violations.append({
            "tool": "ruff", "file": rel, "line": loc.get("row"),
            "rule": rule, "message": msg, "severity": "error",
            "fingerprint": _fingerprint("ruff", rel, rule, msg),
        })
    return violations, "ok"


def _cppcheck(files, root):
    """cppcheck (+ MISRA addon) on C/C++ files.

    NOTE: cppcheck is run on the whole tree (``root``), not just the
    changed files, and findings are filtered to the changed files.
    Per-file runs produce false "new" violations (notably unusedFunction:
    a function called from another file looks unused when its file is
    checked alone). The baseline is built the same way, so whole-tree
    runs are the only ones comparable to it.
    """
    cfiles = [str(f) for f in files
              if str(f).endswith((".c", ".h", ".cpp", ".cc", ".hpp"))]
    if not cfiles:
        return [], "no-c-files"
    if not _which(CPPCHECK_BIN):
        return [], "tool-missing: cppcheck not installed"
    changed = set(_rel(f, root) for f in cfiles)
    # Scan roots: WORK for files under it; otherwise the file's top-level
    # component dir under CIOS_ROOT (e.g. skynet/vm.c lives outside WORK).
    # One cppcheck run per scan root, findings filtered to changed files.
    scan_roots = set()
    for f in cfiles:
        p = Path(f)
        try:
            p.resolve().relative_to(WORK.resolve())
            scan_roots.add(WORK)
        except Exception:
            try:
                rel = p.resolve().relative_to(CIOS_ROOT.resolve())
                scan_roots.add(CIOS_ROOT / rel.parts[0])
            except Exception:
                scan_roots.add(p.parent)
    violations = []
    pat = re.compile(r"^(.*?):(\d+):(\d+): (\w+): (.*) \[([^\]]+)\]$")
    for sroot in sorted(scan_roots):
        cmd = [CPPCHECK_BIN, "--enable=all", "--addon=misra",
               "--inline-suppr", "--suppress=missingInclude",
               "--suppress=missingIncludeSystem",
               "--template={file}:{line}:{column}: {severity}: {message} [{id}]",
               "--error-exitcode=0", str(sroot)]
        rc, out, err = _run(cmd, cwd=str(root), timeout=1200)
        if rc == -2:
            return [], "tool-missing: cppcheck not installed"
        for line in (out + "\n" + err).splitlines():
            m = pat.match(line.strip())
            if not m:
                continue
            fname, lno, _col, sev, msg, rule = m.groups()
            if fname in ("nofile",):
                continue
            if rule == "checkersReport":
                continue
            rel = _rel(fname, root)
            if rel not in changed:
                continue
            violations.append({
                "tool": "cppcheck", "file": rel, "line": int(lno),
                "rule": rule, "message": msg, "severity": sev,
                "fingerprint": _fingerprint("cppcheck", rel, rule, msg),
            })
    return violations, "ok"


def _crate_root(rs_file):
    p = Path(rs_file).resolve()
    for parent in [p.parent] + list(p.parents):
        if (parent / "Cargo.toml").is_file():
            return parent
    return None


def _clippy(files, root):
    """Clippy on Rust files, one cargo run per affected crate."""
    rs = [Path(f) for f in files if str(f).endswith(".rs")]
    if not rs:
        return [], "no-rust-files"
    cargo = _which(CARGO_BIN) or _which(os.path.expanduser("~/.cargo/bin/cargo"))
    if not cargo:
        return [], "tool-missing: cargo not installed"
    crates = {}
    for f in rs:
        crate = _crate_root(f)
        if crate is not None:
            crates.setdefault(crate, []).append(_rel(f, root))
    if not crates:
        return [], "no-crate-found"
    violations = []
    for crate, changed in crates.items():
        cmd = [cargo, "clippy", "--all-targets", "--message-format=json",
               "--", "-D", "warnings"]
        rc, out, err = _run(cmd, cwd=str(crate), timeout=1200)
        if rc == -2:
            return [], "tool-missing: cargo not installed"
        for line in out.splitlines():
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("reason") != "compiler-message":
                continue
            msg = obj.get("message", {}) or {}
            spans = msg.get("spans", []) or []
            primary = next((s for s in spans if s.get("is_primary")), None)
            if not primary:
                continue
            fname = primary.get("file_name", "")
            if not any(fname.endswith(c) or c.endswith(fname) for c in changed):
                # Only report violations in the changed files.
                if not any(changed_c in fname for changed_c in changed):
                    continue
            code = (msg.get("code") or {}).get("code", "?")
            rel = _rel(fname, root)
            text = msg.get("message", "")
            violations.append({
                "tool": "clippy", "file": rel,
                "line": primary.get("line_start"),
                "rule": code, "message": text, "severity": "error",
                "fingerprint": _fingerprint("clippy", rel, code, text),
            })
    return violations, "ok"


def _which(cmd):
    import shutil
    return shutil.which(cmd)


def run_static_analysis(files, baseline_path=None, regenerate_baseline=False,
                        root=None):
    """Static analysis on the changed files (enforcement item 5).

    Returns dict: ok, status ("pass"/"fail"/"tool-unavailable"),
    violations (all found), new_violations (not in baseline),
    baselined (pre-existing, in baseline), tools (per-tool status +
    version), report (str). A NEW violation blocks the merge; a missing
    tool also blocks (never silently skipped).
    """
    root = Path(root) if root else WORK
    files = [Path(f) if Path(f).is_absolute() else (root / f)
             for f in (files or [])]
    files = [f for f in files if f.is_file()]
    cargo = _which(CARGO_BIN) or _which(os.path.expanduser("~/.cargo/bin/cargo"))
    tool_versions = {
        "ruff": _tool_version(RUFF_BIN),
        "cppcheck": _tool_version(CPPCHECK_BIN),
        "cargo": _tool_version(cargo) if cargo else "NOT INSTALLED",
        "clippy": "NOT INSTALLED",
    }
    if cargo:
        try:
            r = subprocess.run([cargo, "clippy", "--version"],
                               capture_output=True, text=True, timeout=30)
            tool_versions["clippy"] = (r.stdout or r.stderr or "").strip() \
                .splitlines()[0] if (r.stdout or r.stderr).strip() else "unknown"
        except Exception:
            pass
    all_v, tool_status = [], {}
    for fn in (_ruff, _cppcheck, _clippy):
        vs, status = fn(files, root)
        all_v.extend(vs)
        tool_status[fn.__name__.lstrip("_")] = status
    baseline, _bdata = load_baseline(baseline_path)
    if regenerate_baseline:
        save_baseline([v["fingerprint"] for v in all_v], tool_versions,
                      baseline_path)
        baseline = set(v["fingerprint"] for v in all_v)
    new_v = [v for v in all_v if v["fingerprint"] not in baseline]
    old_v = [v for v in all_v if v["fingerprint"] in baseline]
    tool_blocked = any(s.startswith("tool-missing") or
                       s.startswith("tool-error")
                       for s in tool_status.values())
    ok = not new_v and not tool_blocked
    status = "pass" if ok else (
        "tool-unavailable" if tool_blocked and not new_v else "fail")
    lines = [
        "static analysis: %s (%d violation(s): %d new, %d baselined)" % (
            status.upper(), len(all_v), len(new_v), len(old_v)),
        "  tools: " + ", ".join(
            "%s=%s (%s)" % (k, tool_versions.get(k, "?"),
                            tool_status.get(k, "?"))
            for k in ("ruff", "cppcheck", "clippy")),
    ]
    for v in new_v[:50]:
        lines.append("  NEW %s %s:%s [%s] %s" % (
            v["tool"], v["file"], v["line"], v["rule"], v["message"][:160]))
    if len(new_v) > 50:
        lines.append("  ... and %d more new violations" % (len(new_v) - 50))
    if old_v:
        by_tool = {}
        for v in old_v:
            by_tool[v["tool"]] = by_tool.get(v["tool"], 0) + 1
        lines.append("  baselined (trending to zero): " + ", ".join(
            "%s=%d" % kv for kv in sorted(by_tool.items())))
    return {"ok": ok, "status": status, "violations": all_v,
            "new_violations": new_v, "baselined": old_v,
            "tools": tool_status, "tool_versions": tool_versions,
            "report": "\n".join(lines)}

# ================================================================ item 7
# Coverage measurement and floor (STANDARDS.md 5.2: Tier 1 90%, Tier 2 80%).
# Never invents a number: a suite with no coverage tooling reports
# status "unmeasured" with coverage_pct None and the closest available
# measure (test pass/fail counts).
# ------------------------------------------------------------------

# Suite catalogue. "roots" are path prefixes (relative to WORK or CIOS_ROOT)
# that map a changed file to this suite. "tier" is the suite's default tier.
SUITES = {
    "skynet": {
        # The 303-test suite lives in /root/cios/skynet (the live tree).
        # WORK/lang/skynet is the repo copy and holds only a subset
        # (61 tests); a merge touching lang/skynet affects the live suite,
        # so coverage is measured there. The host gate's own pytest step
        # still runs the WORK copy.
        "roots": ["lang/skynet", "skynet/"],
        "cwd": CIOS_ROOT / "skynet",
        "tier": 2,
        "cov_package": "skynet",
        "test_args": ["-q", "-p", "no:cacheprovider"],
    },
    "botlib": {
        # The real suite is krakenbot/tests (124) + botlib/tests (278) =
        # 402 tests, run from /root/cios/krakenbot (running from /root/cios
        # breaks collection: 13 import errors, e.g. krakenbot.tickfeed
        # missing). Coverage is measured over both packages the tests
        # exercise (botlib + krakenbot). Measured 2026-11-29: 55.37% --
        # BELOW the Tier 2 80% floor (honest fail; see run log).
        "roots": ["botlib", "krakenbot", "forexbot"],
        "cwd": CIOS_ROOT / "krakenbot",
        "tier": 2,
        "cov_packages": ["botlib", "krakenbot"],
        "test_args": ["-q", "-p", "no:cacheprovider",
                      "tests/", "../botlib/tests/"],
    },
    "reptilian": {
        "roots": ["contrib/reptilian", "languages/Reptilian"],
        "cwd": WORK / "contrib" / "reptilian",
        "tier": 2,
        "cov_package": None,  # Rust: tarpaulin, not coverage.py
        "test_args": [],
    },
    "seal": {
        "roots": ["contrib/seal", "languages/Seal"],
        "cwd": WORK / "contrib" / "seal",
        "tier": 2,
        "cov_package": None,  # .seal tests + python regression tests
        "test_args": ["-q", "-p", "no:cacheprovider",
                      "tests/test_sealc_regression.py",
                      "tests/test_cios_journal.py"],
    },
    "kernel": {
        "roots": ["kernel", "arch", "boot", "tests", "contrib/ai-lang",
                  "contrib/reptilian/tests/test_cios_journal.py"],
        "cwd": WORK,
        "tier": 2,
        "cov_package": None,  # C: no coverage tooling wired (gcov not in gate)
        "test_args": [],
    },
}


def _suite_for_file(path):
    p = str(path).replace(os.sep, "/")
    for name, spec in SUITES.items():
        for root in spec["roots"]:
            if ("/" + root in p) or p.startswith(root) or \
                    p.endswith("/" + root):
                return name
    return None


def _skynet_python():
    if SKYNET_VENV_PY.is_file():
        return str(SKYNET_VENV_PY)
    return sys.executable


def _pytest_with_cov(suite, spec, tmpdir):
    """Run a Python suite under pytest-cov. Returns (pct, passed, failed, note)."""
    cov_json = tmpdir / ("cov-%s.json" % suite)
    py = _skynet_python() if suite == "skynet" else sys.executable
    cmd = [py, "-m", "pytest"] + spec["test_args"]
    cov_pkgs = spec.get("cov_packages") or (
        [spec["cov_package"]] if spec.get("cov_package") else [])
    for pkg in cov_pkgs:
        cmd.append("--cov=%s" % pkg)
    if cov_pkgs:
        cmd += ["--cov-report=term-missing",
                "--cov-report=json:%s" % cov_json]
    rc, out, err = _run(cmd, cwd=str(spec["cwd"]), timeout=1500)
    passed = failed = 0
    m = re.search(r"(\d+) passed", out + err)
    if m:
        passed = int(m.group(1))
    m = re.search(r"(\d+) failed", out + err)
    if m:
        failed = int(m.group(1))
    pct = None
    if cov_json.is_file():
        try:
            pct = float(json.loads(cov_json.read_text())
                        ["totals"]["percent_covered"])
        except Exception:
            pct = None
    note = ""
    if rc != 0 and passed == 0 and failed == 0:
        note = "pytest rc=%d; tail: %s" % (rc, (out + err).strip()[-300:])
    return pct, passed, failed, note, rc


def _cargo_test_with_cov(spec, tmpdir):
    """cargo test (+ tarpaulin if installed) for the Reptilian suite."""
    cargo = _which(CARGO_BIN) or _which(os.path.expanduser("~/.cargo/bin/cargo"))
    if not cargo:
        return None, 0, 0, "cargo not installed", -2
    rc, out, err = _run([cargo, "test", "-q"], cwd=str(spec["cwd"]),
                        timeout=1500)
    # Multi-crate workspace: sum every per-crate "N passed" / "N failed".
    passed = sum(int(n) for n in re.findall(r"(\d+) passed", out + err))
    failed = sum(int(n) for n in re.findall(r"(\d+) failed", out + err))
    tarpaulin = _which("cargo-tarpaulin") or \
        _which(os.path.expanduser("~/.cargo/bin/cargo-tarpaulin"))
    if not tarpaulin:
        return None, passed, failed, \
            "cargo-tarpaulin not installed: no Rust coverage tooling; " \
            "closest measure is test pass count (%d passed, %d failed)" % (
                passed, failed), rc
    report = tmpdir / "tarpaulin-report.json"
    rc2, out2, err2 = _run(
        [tarpaulin, "--out", "Json", "--output-dir", str(tmpdir)],
        cwd=str(spec["cwd"]), timeout=1500)
    pct = None
    if report.is_file():
        try:
            data = json.loads(report.read_text())
            pct = float(data.get("coverage"))
        except Exception:
            pct = None
    if pct is None:
        # Fallback: tarpaulin's stdout summary "43.62% coverage, ...".
        m = re.search(r"(\d+\.\d+)% coverage", out2 + err2)
        if m:
            pct = float(m.group(1))
    if pct is None:
        return None, passed, failed, \
            "tarpaulin ran (rc=%d) but produced no coverage number; tail: %s" % (
                rc2, (out2 + err2).strip()[-300:]), rc
    return pct, passed, failed, "", rc


def measure_coverage(files_or_suite, tier=None, root=None):
    """Measure coverage for a merge's affected suite(s) (enforcement item 7).

    ``files_or_suite``: a suite name ("skynet", "botlib", "reptilian",
    "seal", "kernel") or an iterable of changed file paths (affected
    suites are derived from the paths). ``tier`` overrides the tier used
    for the floor (default: highest tier of the changed files, else the
    suite's default tier).
    Returns dict: ok, status ("pass"/"fail"/"unmeasured"/
    "no-applicable-suite"), coverage_pct (lowest measured suite pct, or
    None), floor, tier, suite_results, report. Below the floor fails;
    unmeasured fails with an explicit reason and no invented number;
    files that map to no suite at all (docs, Tier 1 queue files with no
    suite) pass with status "no-applicable-suite" and a note.
    """
    root = Path(root) if root else WORK
    if isinstance(files_or_suite, str):
        suites = [files_or_suite] if files_or_suite in SUITES else []
        files = []
        if not suites:
            return {"ok": False, "status": "unmeasured", "coverage_pct": None,
                    "floor": None, "tier": tier,
                    "suite_results": [],
                    "report": "coverage: UNKNOWN suite %r (known: %s)" % (
                        files_or_suite, ", ".join(sorted(SUITES)))}
    else:
        files = list(files_or_suite or [])
        suites = sorted({s for s in (_suite_for_file(f) for f in files) if s})
        if not suites:
            return {"ok": True, "status": "no-applicable-suite",
                    "coverage_pct": None,
                    "floor": None, "tier": tier, "suite_results": [],
                    "report": "coverage: NO-APPLICABLE-SUITE -- no changed "
                    "file maps to a known suite (%d file(s)); nothing to "
                    "measure, nothing blocked" % len(files)}
    if tier is None:
        tiers = [tier_for_file(f) for f in files] or \
            [SUITES[s]["tier"] for s in suites]
        tier = max(tiers)
    floor = TIER_FLOOR.get(tier)
    tmpdir = Path("/tmp/std-gate-cov")
    tmpdir.mkdir(parents=True, exist_ok=True)
    results, pcts = [], []
    for suite in suites:
        spec = SUITES[suite]
        if suite == "reptilian":
            pct, passed, failed, note, rc = _cargo_test_with_cov(spec, tmpdir)
            method = "cargo-tarpaulin" if pct is not None else "test-pass-count"
        elif spec.get("cov_package") or spec.get("cov_packages"):
            pct, passed, failed, note, rc = _pytest_with_cov(suite, spec, tmpdir)
            method = "pytest-cov"
        else:
            # Suite with no coverage tooling wired: run its tests, report
            # pass counts only (kernel C, Seal .seal tests).
            if suite == "kernel":
                pct, passed, failed, note, rc = None, 0, 0, \
                    "no C coverage tooling wired in the gate (gcov not " \
                    "configured for the freestanding kernel); closest " \
                    "measure is the host-gate compile + shell-test result", 0
                method = "test-pass-count"
            else:
                pct, passed, failed, note, rc = _pytest_with_cov(
                    suite, spec, tmpdir)
                method = "pytest (no cov package)"
        if pct is not None:
            pcts.append(pct)
        results.append({"suite": suite, "method": method,
                        "coverage_pct": pct, "tests_passed": passed,
                        "tests_failed": failed, "floor": floor, "tier": tier,
                        "note": note, "rc": rc})
    if not results:
        status, ok = "unmeasured", False
    elif any(r["coverage_pct"] is None for r in results):
        status, ok = "unmeasured", False
    elif floor is None:
        status, ok = "pass", True  # Tier 3: reported, no floor
    elif min(pcts) >= floor:
        status, ok = "pass", True
    else:
        status, ok = "fail", False
    lines = ["coverage: %s (tier %d floor %s%%)" % (
        status.upper(), tier,
        ("%.0f" % floor) if floor is not None else "none (Tier 3)")]
    for r in results:
        cov = ("%.2f%%" % r["coverage_pct"]) if r["coverage_pct"] is not None \
            else "UNMEASURED"
        lines.append("  %s: %s via %s (tests %d passed / %d failed)%s" % (
            r["suite"], cov, r["method"], r["tests_passed"],
            r["tests_failed"],
            (" -- " + r["note"]) if r["note"] else ""))
    return {"ok": ok, "status": status,
            "coverage_pct": min(pcts) if pcts else None,
            "floor": floor, "tier": tier, "suite_results": results,
            "report": "\n".join(lines)}


# ------------------------------------------------------------------ combo
def run_all(files, tier=None):
    """Run all three gate checks on a merge's changed files."""
    secrets = scan_secrets(files)
    static = run_static_analysis(files)
    coverage = measure_coverage(files, tier=tier)
    ok = secrets["ok"] and static["ok"] and coverage["ok"]
    report = "\n".join([
        "std_gate: %s" % ("PASS" if ok else "FAIL"),
        secrets["report"], static["report"], coverage["report"],
    ])
    return {"ok": ok, "secrets": secrets, "static": static,
            "coverage": coverage, "report": report}


def selftest():
    """Smoke test: fake secret must block, clean file must pass; tools present."""
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="std-gate-selftest-"))
    bad = tmp / "bad.py"
    # Fake-but-format-valid values (NOT the documented AWS example key).
    # Assembled at runtime so this module's own source contains no literal
    # format-valid secret (the scanner must pass on itself), while the
    # file selftest writes DOES contain the full fake key.
    ghp_tok = "ghp_" + "".join(["abcdefghij", "1234567890", "ABCDEFGHIJ12"])
    aws_tok = "AKIA" + "Z" * 16
    bad.write_text('api_key = "%s"\naws = "%s"\n' % (ghp_tok, aws_tok))
    good = tmp / "good.py"
    good.write_text('API_KEY = "YOUR_KRAKEN_API_KEY"\n'
                    'x = os.environ.get("API_KEY")\n')
    r_bad = scan_secrets([bad])
    r_good = scan_secrets([good])
    tools = {t: _tool_version(c) for t, c in
             (("ruff", RUFF_BIN), ("cppcheck", CPPCHECK_BIN))}
    cargo = _which(CARGO_BIN) or _which(os.path.expanduser("~/.cargo/bin/cargo"))
    tools["cargo"] = _tool_version(cargo) if cargo else "NOT INSTALLED"
    tools["clippy"] = "present" if cargo else "NOT INSTALLED"
    tools["coverage.py"] = _tool_version("coverage")
    tools["pytest"] = _tool_version("pytest")
    ok = (not r_bad["ok"]) and r_good["ok"]
    print("selftest secrets: fake-secret file blocked=%s (want True), "
          "clean file passed=%s (want True)" % (not r_bad["ok"], r_good["ok"]))
    print("selftest tools: " + ", ".join("%s=%s" % kv for kv in tools.items()))
    print("selftest: %s" % ("PASS" if ok else "FAIL"))
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser(description="CIOS standards gate (items 4/5/7)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("secrets", help="secret scan on files")
    p.add_argument("files", nargs="+")
    p = sub.add_parser("static", help="static analysis on files")
    p.add_argument("files", nargs="+")
    p.add_argument("--regen-baseline", action="store_true")
    p = sub.add_parser("coverage", help="coverage for a suite or files")
    p.add_argument("target", nargs="+")
    sub.add_parser("selftest", help="smoke test")
    args = ap.parse_args(argv)
    if args.cmd == "secrets":
        r = scan_secrets(args.files)
        print(r["report"])
        return 0 if r["ok"] else 1
    if args.cmd == "static":
        r = run_static_analysis(args.files,
                                regenerate_baseline=args.regen_baseline)
        print(r["report"])
        return 0 if r["ok"] else 1
    if args.cmd == "coverage":
        target = args.target[0] if len(args.target) == 1 and \
            args.target[0] in SUITES else args.target
        r = measure_coverage(target)
        print(r["report"])
        return 0 if r["ok"] else 1
    if args.cmd == "selftest":
        return 0 if selftest() else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
