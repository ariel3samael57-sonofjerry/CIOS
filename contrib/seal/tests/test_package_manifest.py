"""Tests for the SEAL package manager manifest skeleton (job #2037).

Replaces the previous file, which never collected (stray markdown fence at
the end) and had no parser to import.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from seal.package_manifest import (
    ManifestError,
    dependencies,
    from_legacy,
    load,
    parse,
    satisfies,
)


def _parse_manifest(content: str):
    return parse(content)


def test_parse_minimal_manifest():
    content = """
[package]
name = "example"
version = "0.1.0"
"""
    result = _parse_manifest(content)
    assert isinstance(result, dict)
    assert result.get("package", {}).get("name") == "example"
    assert result.get("package", {}).get("version") == "0.1.0"


def test_parse_manifest_with_dependencies():
    content = """
[package]
name = "example"
version = "0.1.0"

[dependencies]
foo = ">=1.0"
"""
    result = _parse_manifest(content)
    deps = result.get("dependencies", {})
    assert deps["foo"] == ">=1.0"


def test_path_and_version_tables(tmp_path):
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "Seal.toml").write_text(
        '[package]\nname = "app"\nversion = "1.2.3"\nentry = "src/main.seal"\n\n'
        '[dependencies]\nlib = { path = "../lib" }\nfmt = { version = "^0.3" }\nnum = ">=1.0, <2"\n',
        encoding="utf-8")
    m = load(tmp_path / "app")
    d = dependencies(m, root=tmp_path / "app")
    assert d["lib"] == {"path": (tmp_path / "lib").resolve()}
    assert d["fmt"] == {"version": "^0.3"}
    assert d["num"] == {"version": ">=1.0, <2"}


@pytest.mark.parametrize("text,msg", [
    ('[package]\nversion = "0.1.0"\n', "invalid package name"),
    ('[package]\nname = "Bad Name"\nversion = "0.1.0"\n', "invalid package name"),
    ('[package]\nname = "x"\nversion = "1.0"\n', "invalid package version"),
    ('[package]\nname = "x"\nversion = "0.1.0"\nkeyz = "oops"\n', "unknown [package] keys"),
    ('name = "x"\n', "missing [package]"),
    ('[package\nname = "x"\n', "invalid TOML"),
    ('[package]\nname = "x"\nversion = "0.1.0"\n[dependencies]\nfoo = "=>1"\n', "invalid version constraint"),
    ('[package]\nname = "x"\nversion = "0.1.0"\n[dependencies]\nfoo = { git = "https://x" }\n', "exactly one of"),
    ('[package]\nname = "x"\nversion = "0.1.0"\n[dependencies]\nfoo = { path = "https://evil/x" }\n', "only local paths"),
    ('[package]\nname = "x"\nversion = "0.1.0"\n[dependencies]\nfoo = 3\n', "constraint string or table"),
])
def test_invalid_manifests(text, msg):
    with pytest.raises(ManifestError) as caught:
        parse(text)
    assert msg in str(caught.value)


def test_load_missing_file(tmp_path):
    with pytest.raises(ManifestError, match="cannot read"):
        load(tmp_path)


@pytest.mark.parametrize("version,constraint,ok", [
    ("1.4.2", ">=1.0", True),
    ("2.0.0", ">=1.0, <2", False),
    ("1.9.9", ">=1.0, <2", True),
    ("1.2.3", "1.2.3", True),
    ("1.2.4", "1.2.3", False),
    ("1.7.0", "1", True),
    ("1.5.0", "^1.2", True),
    ("2.0.0", "^1.2", False),
    ("0.3.9", "^0.3", True),
    ("0.4.0", "^0.3", False),
    ("0.0.3", "^0.0.3", True),
    ("0.0.4", "^0.0.3", False),
    ("1.2.9", "~1.2", True),
    ("1.3.0", "~1.2", False),
    ("1.0.0-rc1", ">=0.9", False),
    ("1.0.0-rc1", "=1.0.0", True),
])
def test_satisfies(version, constraint, ok):
    assert satisfies(version, constraint) is ok


def test_satisfies_rejects_bad_input():
    with pytest.raises(ManifestError):
        satisfies("1.0", ">=1")
    with pytest.raises(ManifestError):
        satisfies("1.0.0", "")


def test_legacy_examples_convert_and_validate():
    # Every flat example Seal.toml (sealc.parse_seal_toml layout) converts
    # to the structured layout and passes the same validation.
    root = Path(__file__).resolve().parents[1] / "examples"
    tomls = sorted(root.glob("*/Seal.toml"))
    assert len(tomls) >= 4
    for t in tomls:
        m = from_legacy(t.read_text(encoding="utf-8"))
        assert m["package"]["name"]
    app = from_legacy((root / "pkg_app" / "Seal.toml").read_text(encoding="utf-8"))
    d = dependencies(app, root=root / "pkg_app")
    assert d == {"pkg_lib": {"path": (root / "pkg_lib").resolve()}}


def test_from_legacy_rejects_structured_and_bad_deps():
    with pytest.raises(ManifestError, match="already a structured"):
        from_legacy('[package]\nname = "x"\nversion = "0.1.0"\n')
    with pytest.raises(ManifestError, match="invalid legacy dep"):
        from_legacy('name = "x"\nversion = "0.1.0"\ndeps = [""]\n')
    with pytest.raises(ManifestError, match="invalid package version"):
        from_legacy('name = "x"\nversion = "1"\n')
