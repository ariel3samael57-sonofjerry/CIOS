"""SEAL package manager skeleton: Seal.toml manifest parsing and checks.

Offline/local only: it reads manifest text and local paths, never touches
the network. Layout (TOML):

    [package]
    name = "example"          # [a-z][a-z0-9_-]*, max 64 chars
    version = "0.1.0"         # semver MAJOR.MINOR.PATCH[-pre]
    entry = "src/main.seal"   # optional
    description = "..."       # optional

    [dependencies]
    foo = ">=1.0, <2"         # version constraint (string)
    bar = { path = "../bar" } # local path dependency
    baz = { version = "^0.3" }

``parse(text)`` returns the raw table dict (raising ManifestError on any
problem), ``load(path)`` reads a Seal.toml file, ``dependencies(manifest)``
normalizes dependency specs, and ``satisfies(version, constraint)`` checks
a version against a constraint. The legacy flat ``key = value`` Seal.toml
read by sealc.parse_seal_toml stays supported by sealc; this module is the
structured format the package manager builds on.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{0,63}$")
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?$")
PARTIAL_RE = re.compile(r"^(0|[1-9]\d*)(?:\.(0|[1-9]\d*))?(?:\.(0|[1-9]\d*))?$")
CLAUSE_RE = re.compile(r"^(>=|<=|>|<|=|\^|~)?\s*([0-9][0-9.]*)$")
KNOWN_PACKAGE_KEYS = {"name", "version", "entry", "description", "authors", "license", "sources", "output"}


class ManifestError(ValueError):
    """Raised for any malformed or invalid manifest."""


def parse(text: str) -> dict:
    """Parse and validate Seal.toml text. Returns the raw tables as a dict."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise ManifestError(f"invalid TOML: {exc}") from exc
    _validate(data)
    return data


def _validate(data: dict) -> None:
    pkg = data.get("package")
    if not isinstance(pkg, dict):
        raise ManifestError("missing [package] table")
    name = pkg.get("name")
    if not isinstance(name, str) or not NAME_RE.match(name):
        raise ManifestError(f"invalid package name: {name!r}")
    version = pkg.get("version")
    if not isinstance(version, str) or not SEMVER_RE.match(version):
        raise ManifestError(f"invalid package version (want MAJOR.MINOR.PATCH): {version!r}")
    unknown = set(pkg) - KNOWN_PACKAGE_KEYS
    if unknown:
        raise ManifestError(f"unknown [package] keys: {', '.join(sorted(unknown))}")
    deps = data.get("dependencies", {})
    if not isinstance(deps, dict):
        raise ManifestError("[dependencies] must be a table")
    for dep, spec in deps.items():
        _check_dep(dep, spec)


def from_legacy(text: str) -> dict:
    """Convert the flat legacy Seal.toml (top-level name/version/entry/
    sources/deps/output keys, as read by sealc.parse_seal_toml) into the
    structured layout and validate it. Each ``deps`` path becomes a path
    dependency named after its last directory component (lower-cased)."""
    try:
        flat = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise ManifestError(f"invalid TOML: {exc}") from exc
    if "package" in flat:
        raise ManifestError("already a structured manifest; use parse()")
    pkg = {k: flat[k] for k in ("name", "version", "entry", "sources", "output") if k in flat}
    deps = {}
    for d in flat.get("deps") or []:
        if not isinstance(d, str) or not d:
            raise ManifestError(f"invalid legacy dep: {d!r}")
        deps[Path(d).name.lower().replace(".", "-")] = {"path": d}
    data = {"package": pkg, "dependencies": deps}
    _validate(data)
    return data


def load(path: str | Path) -> dict:
    p = Path(path)
    if p.is_dir():
        p = p / "Seal.toml"
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        raise ManifestError(f"cannot read {p}: {exc.strerror or exc}") from exc
    return parse(text)


def dependencies(manifest: dict, root: str | Path | None = None) -> dict:
    """{name: {"version": constraint} | {"path": resolved Path}}. Path deps
    are resolved against ``root`` (the package directory) when given."""
    out = {}
    for dep, spec in (manifest.get("dependencies") or {}).items():
        if isinstance(spec, str):
            out[dep] = {"version": spec}
        elif "path" in spec:
            p = Path(spec["path"])
            out[dep] = {"path": (Path(root) / p).resolve() if root is not None else p}
        else:
            out[dep] = {"version": spec["version"]}
    return out


def satisfies(version: str, constraint: str) -> bool:
    """True when ``version`` (semver) meets every comma-separated clause of
    ``constraint``. ``^1.2`` means >=1.2.0,<2.0.0 (``^0.3`` -> <0.4.0);
    ``~1.2`` means >=1.2.0,<1.3.0; a bare version means exactly it (or the
    prefix range for a partial like ``1``). Pre-releases never satisfy a
    constraint unless pinned exactly."""
    m = SEMVER_RE.match(version)
    if not m:
        raise ManifestError(f"invalid version: {version!r}")
    v = tuple(int(x) for x in m.groups()[:3])
    pre = m.group(4)
    for clause in _clauses(constraint):
        op, parts = clause
        lo = tuple(parts + [0] * (3 - len(parts)))
        if op == "=" and pre:
            if version != ".".join(map(str, lo)) + pre:
                return False
            continue
        if pre:
            return False
        if op in ("", "="):
            if len(parts) == 3:
                ok = v == lo
            else:
                ok = v[:len(parts)] == tuple(parts)
        elif op == ">=":
            ok = v >= lo
        elif op == ">":
            ok = v > lo
        elif op == "<=":
            ok = v <= lo
        elif op == "<":
            ok = v < lo
        elif op == "^":
            first = next((i for i, x in enumerate(lo) if x), len(parts) - 1)
            first = min(first, len(parts) - 1)
            hi = list(lo[: first + 1])
            hi[first] += 1
            hi = tuple(hi + [0] * (3 - len(hi)))
            ok = lo <= v < hi
        else:  # "~"
            k = 1 if len(parts) >= 2 else 0
            hi = list(lo[: k + 1])
            hi[k] += 1
            hi = tuple(hi + [0] * (3 - len(hi)))
            ok = lo <= v < hi
        if not ok:
            return False
    return True


def _clauses(constraint: str) -> list:
    if not isinstance(constraint, str) or not constraint.strip():
        raise ManifestError(f"empty version constraint: {constraint!r}")
    out = []
    for raw in constraint.split(","):
        m = CLAUSE_RE.match(raw.strip())
        if not m or not PARTIAL_RE.match(m.group(2)):
            raise ManifestError(f"invalid version constraint: {raw.strip()!r}")
        out.append((m.group(1) or "", [int(x) for x in m.group(2).split(".")]))
    return out


def _check_dep(dep: str, spec) -> None:
    if not NAME_RE.match(dep):
        raise ManifestError(f"invalid dependency name: {dep!r}")
    if isinstance(spec, str):
        _clauses(spec)
        return
    if not isinstance(spec, dict):
        raise ManifestError(f"dependency {dep}: expected a constraint string or table")
    keys = set(spec)
    if keys == {"path"} and isinstance(spec["path"], str) and spec["path"]:
        if "://" in spec["path"]:
            raise ManifestError(f"dependency {dep}: only local paths are allowed (offline package manager)")
        return
    if keys == {"version"} and isinstance(spec["version"], str):
        _clauses(spec["version"])
        return
    raise ManifestError(f"dependency {dep}: use exactly one of path = \"...\" or version = \"...\"")
