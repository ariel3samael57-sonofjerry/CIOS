"""SEAL package manifest parsing.

A SEAL package manifest is TOML: a [package] table with name/version
and an optional [dependencies] table mapping package names to version
constraints, e.g.::

    [package]
    name = "example"
    version = "0.1.0"

    [dependencies]
    foo = ">=1.0"

``parse`` returns the manifest as a plain dict (the parsed TOML
document) after validating that the required package fields exist.
"""

import tomllib

__all__ = ["parse", "ManifestError"]


class ManifestError(ValueError):
    """Raised when a manifest is malformed or missing required fields."""


def parse(content: str) -> dict:
    """Parse manifest *content* (TOML text) into a dict.

    Raises ManifestError on invalid TOML or when [package] name/version
    are missing.
    """
    if not isinstance(content, str):
        raise ManifestError("manifest content must be text")
    try:
        doc = tomllib.loads(content)
    except tomllib.TOMLDecodeError as exc:
        raise ManifestError(f"invalid manifest TOML: {exc}") from exc
    package = doc.get("package")
    if not isinstance(package, dict):
        raise ManifestError("manifest missing [package] table")
    for field in ("name", "version"):
        if not package.get(field):
            raise ManifestError(f"manifest [package] missing {field!r}")
    deps = doc.get("dependencies", {})
    if not isinstance(deps, dict):
        raise ManifestError("[dependencies] must be a table")
    return doc
