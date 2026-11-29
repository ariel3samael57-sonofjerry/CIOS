"""Skynet docs/examples handoff to lang-sync (stdlib only).

Enumerates the Skynet tree's `docs/` and `examples/` directories and
produces a sha256 manifest in exactly the format lang-sync consumes —
the same four tab-separated columns its `hash_tree()` writes to
`current_hashes.tsv` (`tree`, relative path, size, sha256) — so
lang-sync can compare the handoff against `last_synced.tsv` without a
second sync path. This module does not sync anything itself: lang-sync
(`/root/cios/bin/lang-sync.sh`) remains the only sync, GitHub PR flow
plus additive Drive copy (`rclone copy --ignore-existing`).

Before handing off, `validate()` checks every file for secret-looking
content (private-key blocks, cloud/GitHub tokens). A file that fails
validation is reported, never silently synced: lang-sync skips secret
files by name (`skip_relpath`), but a secret pasted into a doc would
not be caught by name alone.

Exclusions mirror lang-sync.sh's `skip_relpath` (kept in sync by hand;
if that function changes, update `_is_excluded` here to match): build
and cache directories, backup/object files, secret-named files, and
personal/off-limits paths.

Usage (from the repo root):

    python -m skynet.web3.docs            # TSV manifest on stdout
    python -m skynet.web3.docs --check    # validate only; exit 1 on issues
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional

TREE = "skynet"
DOCS_DIR = "docs"
EXAMPLES_DIR = "examples"
VERSION_FILE = "VERSION"

# Path segments lang-sync never syncs (its skip_relpath, mirrored here).
_EXCLUDED_DIRS = {
    ".venv", ".git", "__pycache__", "node_modules", ".pytest_cache",
    ".bench", "dist", "build",
}
_EXCLUDED_SUFFIXES = (".pyc", ".pyo", ".so", ".o", ".bak")
_SECRET_BASENAMES = {
    ".env", ".git-credentials", "github_token", "authorized_keys",
    "known_hosts", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
}
_SECRET_SUFFIXES = (".pem", ".key", ".p12", ".pfx")
_EXCLUDED_NAME_PARTS = (
    "ember quest", "playearn", "play-earn",
    ".secret", "secret", "credential", "apikey", "api_key",
)
_EXCLUDED_PATH_PARTS = ("/tax/", "/personal/", "/legal/", "/medical/")

# Secret-looking content: a doc/example must never contain these.
_SECRET_PATTERNS = [
    ("private-key-block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("generic-api-key", re.compile(r"(?i)\bapi[_-]?key\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
]


class ManifestEntry(NamedTuple):
    path: str  # repo-relative, e.g. docs/web3-dsl.md
    size: int
    sha256: str


def default_root() -> Path:
    """The Skynet tree root (this file lives at <root>/skynet/web3/docs.py)."""
    return Path(__file__).resolve().parents[2]


def _is_excluded(rel: Path) -> bool:
    """True if lang-sync would skip this repo-relative path."""
    lower = rel.as_posix().lower()
    if any(part in _EXCLUDED_DIRS for part in rel.parts):
        return True
    if rel.suffix.lower() in _EXCLUDED_SUFFIXES or lower.endswith(".bak-"):
        return True
    if rel.name.lower() in _SECRET_BASENAMES or rel.name.lower().startswith(".env."):
        return True
    if any(rel.name.lower().endswith(suffix) for suffix in _SECRET_SUFFIXES):
        return True
    if any(part in lower for part in _EXCLUDED_NAME_PARTS):
        return True
    if any(part in ("/" + lower + "/") for part in _EXCLUDED_PATH_PARTS):
        return True
    return False


def iter_files(root: Path) -> List[ManifestEntry]:
    """Docs + examples under `root`, sorted, with size and sha256."""
    entries: List[ManifestEntry] = []
    for subdir in (DOCS_DIR, EXAMPLES_DIR):
        base = Path(root) / subdir
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if _is_excluded(rel):
                continue
            data = path.read_bytes()
            entries.append(ManifestEntry(
                path=rel.as_posix(),
                size=len(data),
                sha256=hashlib.sha256(data).hexdigest(),
            ))
    entries.sort(key=lambda e: e.path)
    return entries


def read_version(root: Path) -> str:
    """Skynet version from the VERSION file (lang-sync appends -ec2 itself)."""
    version_file = Path(root) / VERSION_FILE
    try:
        return version_file.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError):
        return "unknown"


def build_manifest(root: Optional[Path] = None) -> Dict[str, object]:
    """The handoff manifest: tree, version, and one entry per file."""
    root = Path(root) if root is not None else default_root()
    return {
        "tree": TREE,
        "version": read_version(root),
        "files": [entry._asdict() for entry in iter_files(root)],
    }


def manifest_tsv(manifest: Dict[str, object]) -> str:
    """Render a manifest in lang-sync's current_hashes.tsv columns."""
    lines = []
    for entry in manifest["files"]:  # type: ignore[union-attr]
        lines.append("%s\t%s\t%d\t%s" % (
            manifest["tree"], entry["path"], entry["size"], entry["sha256"]))
    return "\n".join(lines) + ("\n" if lines else "")


def validate(root: Optional[Path] = None) -> List[str]:
    """Check the handoff for problems; returns issue strings (empty = clean)."""
    root = Path(root) if root is not None else default_root()
    issues: List[str] = []
    for subdir in (DOCS_DIR, EXAMPLES_DIR):
        if not (root / subdir).is_dir():
            issues.append("missing directory: %s" % subdir)
    entries = iter_files(root)
    if not entries:
        issues.append("no docs/examples found under %s" % root)
    for entry in entries:
        path = root / entry.path
        try:
            text = path.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeDecodeError) as exc:
            issues.append("%s: unreadable (%s)" % (entry.path, exc))
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for name, pattern in _SECRET_PATTERNS:
                if pattern.search(line):
                    issues.append("%s:%d: secret pattern (%s)" % (entry.path, lineno, name))
    return issues


def handoff(root: Optional[Path] = None) -> Dict[str, object]:
    """The single entry lang-sync consumes: manifest plus validation issues."""
    root = Path(root) if root is not None else default_root()
    manifest = build_manifest(root)
    manifest["issues"] = validate(root)
    return manifest


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Skynet docs/examples handoff to lang-sync")
    parser.add_argument("--root", default=None, help="Skynet tree root (default: derived from this file)")
    parser.add_argument("--check", action="store_true", help="validate only; exit 1 on issues")
    args = parser.parse_args(argv)
    root = Path(args.root) if args.root else default_root()
    issues = validate(root)
    if args.check:
        for issue in issues:
            print("issue: %s" % issue, file=sys.stderr)
        return 1 if issues else 0
    for issue in issues:
        print("warning: %s" % issue, file=sys.stderr)
    sys.stdout.write(manifest_tsv(build_manifest(root)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
