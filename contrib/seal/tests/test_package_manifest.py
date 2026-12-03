import pytest


def _parse_manifest(content: str):
    """
    Helper that tries to locate the SEAL manifest parsing entry point.
    Supports either ``seal.package_manifest.parse`` or ``seal.manifest.parse_manifest``.
    """
    try:
        from seal.package_manifest import parse as parse_func
    except ImportError:
        try:
            from seal.manifest import parse_manifest as parse_func
        except ImportError as exc:
            raise ImportError("No known manifest parser found in SEAL package") from exc
    return parse_func(content)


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
    assert isinstance(result, dict)
    deps = result.get("dependencies", {})
    assert "foo" in deps
    assert deps["foo"] == ">=1.0"
```
