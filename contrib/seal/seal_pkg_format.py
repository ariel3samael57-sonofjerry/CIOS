"""Seal.toml package-manifest formatter skeleton (job #2554).

Rewrites a flat ``Seal.toml`` (the line-based layout read by
``sealc.parse_seal_toml``) into one canonical form, without changing what
``parse_seal_toml`` reads from it:

* A leading comment block followed by a blank line stays at the top.
* Known keys come out in a fixed order: name, version, entry, sources, deps,
  output. Only keys present in the input are written (defaults such as
  ``name`` = directory name stay implicit).
* Strings use double quotes; lists are one line: ``deps = ["../a", "../b"]``.
* A repeated key keeps its last value, which is the value the reader uses.
* Comments directly above a known key move with that key.
* Unknown keys and any other lines are kept verbatim, in input order, after
  the known keys, so nothing is lost.
* Output ends with exactly one newline; blank-line runs collapse.

``format_manifest(text)`` is pure and idempotent. ``main()`` is a small CLI:
``python3 seal_pkg_format.py [--check] DIR_OR_FILE...``; ``sealc pkg fmt``
calls the same code. Paper/testnet only; manifests must never hold keys,
wallets or secrets.
"""

from __future__ import annotations

import argparse
import pathlib
import sys

__all__ = ["KEY_ORDER", "format_manifest", "format_path", "main"]

KEY_ORDER = ("name", "version", "entry", "sources", "deps", "output")
LIST_KEYS = ("sources", "deps")


def _unquote(val: str) -> str:
    return val.strip().strip('"').strip("'")


def _list_items(val: str) -> list[str]:
    inner = val.strip().strip("[]")
    return [_unquote(x) for x in inner.split(",") if x.strip()]


def _render(key: str, raw_val: str) -> str:
    if key in LIST_KEYS:
        items = ", ".join(f'"{x}"' for x in _list_items(_unquote(raw_val)))
        return f"{key} = [{items}]"
    return f'{key} = "{_unquote(raw_val)}"'


def format_manifest(text: str) -> str:
    lines = text.splitlines()
    header: list[str] = []
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    j = i
    while j < len(lines) and lines[j].strip().startswith("#"):
        j += 1
    # A leading comment block is a file header only when a blank line (or
    # EOF) ends it; otherwise it belongs to the first key below it.
    if j > i and (j == len(lines) or not lines[j].strip()):
        header = [ln.rstrip() for ln in lines[i:j]]
        i = j
    known: dict[str, tuple[list[str], str]] = {}
    other: list[str] = []
    pending_comments: list[str] = []
    for raw in lines[i:]:
        line = raw.strip()
        if not line:
            if pending_comments:
                other.extend(pending_comments)
                pending_comments = []
            continue
        if line.startswith("#"):
            pending_comments.append(raw.rstrip())
            continue
        key, sep, val = line.partition("=")
        key = key.strip()
        if sep and key in KEY_ORDER:
            prev_comments = known[key][0] if key in known else []
            known[key] = (prev_comments + pending_comments, val)
        else:
            other.extend(pending_comments)
            other.append(raw.rstrip())
        pending_comments = []
    other.extend(pending_comments)
    out: list[str] = []
    if header:
        out.extend(header)
        out.append("")
    for key in KEY_ORDER:
        if key in known:
            comments, val = known[key]
            out.extend(comments)
            out.append(_render(key, val))
    if other:
        if out and out[-1] != "":
            out.append("")
        out.extend(other)
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n" if out else ""


def format_path(path: pathlib.Path, check: bool = False) -> bool:
    """Format one Seal.toml in place (or just check). Returns True if it changes."""
    old = path.read_text(encoding="utf-8")
    new = format_manifest(old)
    if new != old and not check:
        path.write_text(new, encoding="utf-8")
    return new != old


def _targets(args: list[str]) -> list[pathlib.Path]:
    out = []
    for a in args:
        p = pathlib.Path(a)
        out.append(p / "Seal.toml" if p.is_dir() else p)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="format Seal.toml manifests")
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--check", action="store_true", help="exit 1 if any file would change")
    a = ap.parse_args(argv)
    changed = 0
    for t in _targets(a.paths or ["."]):
        if not t.is_file():
            print(f"pkg fmt: no Seal.toml at {t}", file=sys.stderr)
            return 2
        if format_path(t, a.check):
            changed += 1
            print(f"{'would reformat' if a.check else 'formatted'} {t}")
    if a.check and changed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
