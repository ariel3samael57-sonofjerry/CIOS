#!/usr/bin/env python3
"""Tests for tools/anti_stub_gate.py (jobs #16970/#17086).

Run: python3 -m pytest tests/test_anti_stub_gate.py -q
Each seeded stub diff must FAIL; a real impl+test diff must PASS.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import anti_stub_gate as gate


def make_repo(tmp_path, files):
    repo = tmp_path / "repo"
    repo.mkdir()
    def git(*args):
        subprocess.run(["git", "-C", str(repo), *args], check=True,
                       capture_output=True)
    git("init", "-q")
    git("config", "user.email", "gate@test")
    git("config", "user.name", "gate")
    (repo / "README.md").write_text("seed\n")
    git("add", "-A"); git("commit", "-qm", "seed")
    base = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    for rel, content in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
    git("add", "-A"); git("commit", "-qm", "change")
    return str(repo), base


def judge(tmp_path, files):
    repo, base = make_repo(tmp_path, files)
    fails, _ = gate.judge_diff(repo, base, "HEAD", False)
    return fails


def test_marker_diff_fails(tmp_path):
    fails = judge(tmp_path, {"mod.py": "# parity stub for J10\nx = 1\n"})
    assert any("stub marker" in f for f in fails)


def test_comment_only_diff_fails(tmp_path):
    fails = judge(tmp_path, {"mod.py": "# real dispatch only\n# soon\n"})
    assert any("comment/blank-only" in f for f in fails)


def test_pass_only_and_return_constant_fail(tmp_path):
    fails = judge(tmp_path, {"mod.py": "def a():\n    pass\n\n"
                                       "def b():\n    return 0\n"})
    assert any("pass-only" in f for f in fails)
    assert any("return-constant" in f for f in fails)


def test_protected_tiny_diff_without_tests_fails(tmp_path):
    # Shape of the 11 SEAL SIEGE stub PRs: +1 line, no tests.
    fails = judge(tmp_path, {
        "contrib/seal/security/siege_sensor.seal": "  run_it();\n"})
    assert any("substantive added lines" in f for f in fails)
    assert any("no accompanying test" in f for f in fails)


def test_protected_big_diff_without_tests_fails(tmp_path):
    body = "\n".join(f"  step_{i}(x);" for i in range(70)) + "\n"
    fails = judge(tmp_path, {
        "contrib/seal/security/siege_redteam.seal": body})
    assert any("no accompanying test" in f for f in fails)
    assert not any("substantive added lines" in f for f in fails)


def test_protected_real_diff_with_tests_passes(tmp_path):
    body = "\n".join(f"  step_{i}(x);" for i in range(60)) + "\n"
    fails = judge(tmp_path, {
        "contrib/seal/security/siege_sensor.seal": body,
        "contrib/seal/security/tests/test_sensor.py":
            "def test_sensor():\n    assert True\n"})
    assert fails == []


def test_real_unprotected_diff_passes(tmp_path):
    fails = judge(tmp_path, {
        "kernel/opt.c": "int opt(int x) { return x * 2 + 1; }\n",
        "tests/test_opt.c": "int main(void) { return 0; }\n"})
    assert fails == []


def test_docs_and_tests_exempt(tmp_path):
    fails = judge(tmp_path, {
        "docs/plan.md": "replace the stub later\n",
        "tests/test_x.py": "# placeholder fixture\n"
                           "def test_x():\n    assert True\n"})
    assert fails == []


def test_server_mirror_exempt(tmp_path):
    # server/ is a verbatim live mirror (job #17277 sync), not a
    # generated patch; marker words there must not fail the gate.
    fails = judge(tmp_path, {"server/queue/mod.py": "# parity stub" + chr(10) + "x = 1" + chr(10)})
    assert fails == []
