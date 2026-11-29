"""Offline tests for skynet.web3.docs (lang-sync handoff)."""

import hashlib
from pathlib import Path

import pytest

from skynet.web3.docs import (
    build_manifest,
    default_root,
    handoff,
    iter_files,
    manifest_tsv,
    validate,
)


def make_root(tmp_path, files):
    """Build a fake Skynet tree: {relative path: content}."""
    for rel, content in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    (tmp_path / "VERSION").write_text("0.1.1\n", encoding="utf-8")
    return tmp_path


GOOD_FILES = {
    "docs/web3-dsl.md": "# Web3 DSL\n",
    "docs/guide.md": "# Guide\n",
    "examples/hello.sky": 'println("hi")\n',
    "examples/fizzbuzz.sky": "// fizzbuzz\n",
}


def test_manifest_enumerates_docs_and_examples(tmp_path):
    root = make_root(tmp_path, GOOD_FILES)
    manifest = build_manifest(root)
    assert manifest["tree"] == "skynet"
    assert manifest["version"] == "0.1.1"
    paths = [f["path"] for f in manifest["files"]]
    assert paths == ["docs/guide.md", "docs/web3-dsl.md",
                     "examples/fizzbuzz.sky", "examples/hello.sky"]
    hello = [f for f in manifest["files"] if f["path"] == "examples/hello.sky"][0]
    assert hello["size"] == len('println("hi")\n')
    assert hello["sha256"] == hashlib.sha256(b'println("hi")\n').hexdigest()


def test_manifest_tsv_matches_lang_sync_columns(tmp_path):
    root = make_root(tmp_path, GOOD_FILES)
    lines = manifest_tsv(build_manifest(root)).strip().split("\n")
    assert len(lines) == 4
    for line in lines:
        tree, rel, size, digest = line.split("\t")
        assert tree == "skynet"
        assert rel.startswith(("docs/", "examples/"))
        assert size.isdigit()
        assert len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)


def test_exclusions_mirror_lang_sync(tmp_path):
    files = dict(GOOD_FILES)
    files["docs/__pycache__/cached.pyc"] = "junk"
    files["docs/dist/built.md"] = "# built\n"
    files["docs/.env"] = "TOKEN=abc\n"
    files["docs/key.pem"] = "key\n"
    files["docs/notes.bak"] = "old\n"
    files["docs/secret-notes.md"] = "# secret\n"
    root = make_root(tmp_path, files)
    paths = [e.path for e in iter_files(root)]
    assert paths == ["docs/guide.md", "docs/web3-dsl.md",
                     "examples/fizzbuzz.sky", "examples/hello.sky"]


def test_validate_flags_secrets(tmp_path):
    files = dict(GOOD_FILES)
    files["docs/leaked.md"] = "key:\n-----BEGIN RSA PRIVATE KEY-----\nabc\n"
    files["examples/token.sky"] = '// token ghp_abcdefghij0123456789\n'
    root = make_root(tmp_path, files)
    issues = validate(root)
    assert any("leaked.md" in i and "private-key-block" in i for i in issues)
    assert any("token.sky" in i and "github-token" in i for i in issues)


def test_validate_clean_tree(tmp_path):
    root = make_root(tmp_path, GOOD_FILES)
    assert validate(root) == []


def test_validate_missing_dirs(tmp_path):
    root = make_root(tmp_path, {})
    issues = validate(root)
    assert "missing directory: docs" in issues
    assert "missing directory: examples" in issues
    assert any("no docs/examples found" in i for i in issues)


def test_handoff_on_real_tree():
    root = default_root()
    assert (root / "docs" / "web3-dsl.md").is_file()
    result = handoff(root)
    paths = [f["path"] for f in result["files"]]
    assert "docs/web3-dsl.md" in paths
    assert "examples/hello.sky" in paths
    assert "examples/fizzbuzz.sky" in paths
    assert result["issues"] == []
    assert result["version"] == "0.1.1"
