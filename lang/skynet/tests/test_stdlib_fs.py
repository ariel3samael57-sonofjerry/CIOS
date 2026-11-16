"""Tests for the server-only Skynet fs stdlib module."""

from __future__ import annotations

import pytest

from skynet.errors import SkynetError
from skynet.evaluator import run_source


def run(source: str, **kwargs):
    filename = kwargs.pop("filename", "<test>")
    return run_source(source, filename=filename, **kwargs)


def printed(source: str, **kwargs) -> str:
    _value, output = run(source, **kwargs)
    return output


def failure(source: str, **kwargs) -> SkynetError:
    with pytest.raises(SkynetError) as caught:
        run(source, **kwargs)
    return caught.value


@pytest.fixture
def fs_root(tmp_path, monkeypatch):
    write_root = tmp_path / "out"
    write_root.mkdir()
    monkeypatch.setenv("SKYNET_FS_WRITE_ROOT", str(write_root))
    deny = tmp_path / "protected"
    deny.mkdir()
    (deny / "secret-dir").mkdir()
    monkeypatch.setenv("SKYNET_FS_DENY_PREFIXES", str(deny / "secret-dir"))
    src = tmp_path / "src"
    src.mkdir()
    (src / "hello.txt").write_text("hello\n", encoding="utf-8")
    (src / "sub").mkdir()
    (src / "sub" / "note.md").write_text("# note\n", encoding="utf-8")
    (src / ".env").write_text("DO_NOT_READ=1\n", encoding="utf-8")
    return tmp_path


def test_fs_list_read_and_walk(fs_root):
    src = fs_root / "src"
    hello = src / "hello.txt"
    source = (
        'import "fs";\n'
        f'let listed = unwrap(fs.list_dir("{src}"));\n'
        "print(len(listed));\n"
        "let mut saw_hello = false;\n"
        "let mut saw_env = false;\n"
        "for n in listed {\n"
        '    if n == "hello.txt" { saw_hello = true; }\n'
        '    if n == ".env" { saw_env = true; }\n'
        "}\n"
        "print(saw_hello);\n"
        "print(saw_env);\n"
        f'print(unwrap(fs.read_text("{hello}")));\n'
        f'let files = unwrap(fs.walk_files("{src}"));\n'
        "print(len(files));\n"
    )
    out = printed(source, source_path=fs_root / "main.sky")
    assert out == "2\ntrue\nfalse\nhello\n\n2\n"


def test_fs_write_only_under_root(fs_root):
    dest = fs_root / "out" / "report.md"
    outside = fs_root / "src" / "nope.md"
    source = (
        'import "fs";\n'
        f'let ok = fs.write_text("{dest}", "# title\\n");\n'
        "print(is_ok(ok));\n"
        f'print(unwrap(fs.read_text("{dest}")));\n'
        f'let bad = fs.write_text("{outside}", "nope");\n'
        "print(is_err(bad));\n"
        "print(unwrap_err(bad));\n"
    )
    out = printed(source, source_path=fs_root / "main.sky")
    assert out == "true\n# title\n\ntrue\nwrites are only allowed under the fs write root\n"
    assert dest.read_text(encoding="utf-8") == "# title\n"
    assert not outside.exists()


def test_fs_refuses_secret_names(fs_root):
    env_path = fs_root / "src" / ".env"
    out_env = fs_root / "out" / ".env"
    source = (
        'import "fs";\n'
        f'let got = fs.read_text("{env_path}");\n'
        "print(is_err(got));\n"
        "print(unwrap_err(got));\n"
        f'let wrote = fs.write_text("{out_env}", "x=1");\n'
        "print(is_err(wrote));\n"
    )
    out = printed(source, source_path=fs_root / "main.sky")
    assert out == "true\nrefused: secret or credential path\ntrue\n"
    assert not out_env.exists()


def test_fs_join_and_write_root(fs_root):
    source = (
        'import "fs";\n'
        'print(unwrap(fs.basename("/tmp/a/b.md")));\n'
        'print(unwrap(fs.dirname("/tmp/a/b.md")));\n'
        'print(unwrap(fs.join("/tmp", "a", "b.md")));\n'
        "let root = unwrap(fs.write_root());\n"
        "print(len(root) > 0);\n"
    )
    out = printed(source, source_path=fs_root / "main.sky")
    lines = out.splitlines()
    assert lines[0] == "b.md"
    assert lines[1].endswith("a")
    assert "b.md" in lines[2]
    assert lines[3] == "true"


def test_fs_type_faults(fs_root):
    err = failure('import "fs"; fs.read_text(1);\n', source_path=fs_root / "main.sky")
    assert "expected str" in err.message
