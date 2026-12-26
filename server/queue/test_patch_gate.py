"""Seeded bad-patch tests for gate 2 (patch_gate). Run: python3 -m pytest test_patch_gate.py"""
import os, subprocess, sys, textwrap
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import patch_gate as pg


def git(wt, *a):
    subprocess.run(["git", "-C", str(wt), *a], check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})


@pytest.fixture
def repo(tmp_path):
    wt = tmp_path / "r"; (wt / "pkg").mkdir(parents=True); (wt / "docs").mkdir()
    (wt / "pkg/helpers.py").write_text("def helper(x):\n    return x + 1\n")
    (wt / "pkg/user.py").write_text("from helpers import helper\n\ndef go():\n    return helper(1)\n")
    (wt / "docs/guide.md").write_text("g\n")
    git(wt, "init", "-q", "-b", "main"); git(wt, "add", "-A"); git(wt, "commit", "-qm", "base")
    return wt


def gate(wt, **kw):
    return pg.run_gate2(wt, "HEAD", job_id=1, metrics_path=str(wt.parent / "m.jsonl"), **kw)


def test_clean_patch(repo):
    (repo / "pkg/new.py").write_text("import json\n\ndef f():\n    return json.dumps({})\n")
    r = gate(repo)
    assert r["status"] == "clean" and r["ok"]


def test_bad_path_is_corrected_in_place(repo):
    (repo / "pkg/loader.py").write_text('import os\nPATH = "wrongdir/guide.md"\ndef p():\n    return os.path.exists(PATH)\n')
    r = gate(repo)
    assert r["status"] == "corrected" and r["ok"]
    assert 'docs/guide.md' in (repo / "pkg/loader.py").read_text()
    assert any("wrongdir/guide.md -> docs/guide.md" in x for x in r["corrected_in_place"])


def test_unresolvable_path_fails_with_report(repo):
    (repo / "pkg/loader.py").write_text('PATH = "docs/does-not-exist.md"\n')
    r = gate(repo)
    assert r["status"] == "unfixable" and not r["ok"]
    assert any(x["kind"] == "path" for x in r["findings"])


def test_missing_import_is_corrected(repo):
    (repo / "pkg/j.py").write_text("def dump(x):\n    return json.dumps(x)\n")
    r = gate(repo)
    assert r["status"] == "corrected" and r["ok"]
    assert "import json" in (repo / "pkg/j.py").read_text()


def test_typoed_local_import_is_corrected(repo):
    (repo / "pkg/u2.py").write_text("from helpers_ import helper\n")  # near-miss of helpers
    r = gate(repo)
    assert r["ok"] and "from helpers import helper" in (repo / "pkg/u2.py").read_text()


def test_unresolved_import_fails(repo):
    (repo / "pkg/u3.py").write_text("import totally_missing_module_zz\n")
    r = gate(repo)
    assert not r["ok"] and any(x["kind"] == "import" for x in r["findings"])


def test_dangling_reference_after_rename_is_fixed(repo):
    (repo / "pkg/helpers.py").write_text("def helper_v2(x):\n    return x + 2\n")  # helper renamed
    r = gate(repo)
    assert r["status"] == "corrected" and r["ok"], r
    assert "helper_v2" in (repo / "pkg/user.py").read_text()


def test_dangling_reference_after_removal_fails(repo):
    (repo / "pkg/helpers.py").write_text("X = 1\n")  # helper removed, user.py still calls it
    r = gate(repo)
    assert not r["ok"] and any(x["kind"] == "dangling" for x in r["findings"])


def test_identical_duplicate_def_removed_different_fails(repo):
    (repo / "pkg/d.py").write_text("def a():\n    return 1\n\ndef a():\n    return 1\n")
    r = gate(repo)
    assert r["ok"] and (repo / "pkg/d.py").read_text().count("def a") == 1
    (repo / "pkg/e.py").write_text("def a():\n    return 1\n\ndef a():\n    return 2\n")
    r = gate(repo)
    assert not r["ok"] and any(x["kind"] == "duplicate" for x in r["findings"])


def test_syntax_error_fails(repo):
    (repo / "pkg/bad.py").write_text("def broken(:\n")
    r = gate(repo)
    assert not r["ok"] and any(x["kind"] == "parse" for x in r["findings"])


def test_touched_module_tests_run_and_failure_reported(repo):
    (repo / "pkg/calc.py").write_text("def add(a, b):\n    return a - b\n")
    (repo / "pkg/test_calc.py").write_text("from calc import add\n\ndef test_add():\n    assert add(1, 2) == 3\n")
    git(repo, "add", "-A")
    r = gate(repo)
    assert not r["ok"] and any(x["kind"] == "test" for x in r["findings"])
    (repo / "pkg/calc.py").write_text("def add(a, b):\n    return a + b\n")
    assert gate(repo)["ok"]


def test_secret_and_wallet_files_never_touched(repo):
    (repo / ".env").write_text('PATH = "wrongdir/guide.md"\n')
    (repo / "pkg/wallet_keys.py").write_text("def f():\n    return json.dumps(1)\n")
    r = gate(repo)
    assert (repo / ".env").read_text() == 'PATH = "wrongdir/guide.md"\n'
    assert "import json" not in (repo / "pkg/wallet_keys.py").read_text()


def test_metrics_line_written(repo):
    (repo / "pkg/j.py").write_text("def dump(x):\n    return json.dumps(x)\n")
    gate(repo)
    import json as _j
    lines = (repo.parent / "m.jsonl").read_text().strip().splitlines()
    rec = _j.loads(lines[-1])
    assert rec["status"] == "corrected" and rec["corrected"] == 1 and rec["job"] == 1
