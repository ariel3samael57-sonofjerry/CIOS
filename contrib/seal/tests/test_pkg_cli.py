"""Job #702: unit tests for the SEAL package-manager CLI (sealc pkg ...).

Runs `sealc.py pkg init|add|lock|status` in temp dirs: no network, local
path deps only.
"""

import json
import pathlib
import subprocess
import sys

import pytest

SEAL = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SEAL))
import sealc


def pkg(tmp, *args):
    return subprocess.run(
        [sys.executable, str(SEAL / "sealc.py"), "pkg", *args, "-C", str(tmp)],
        check=False,
        capture_output=True,
        text=True,
    )


def test_init_creates_manifest(tmp_path):
    r = pkg(tmp_path, "init", "--name", "demo")
    assert r.returncode == 0, r.stderr
    assert "package initialized" in r.stdout
    cfg = sealc.parse_seal_toml(tmp_path / "Seal.toml")
    assert cfg["name"] == "demo"


def test_add_is_idempotent_and_parses_back(tmp_path):
    pkg(tmp_path, "init", "--name", "demo")
    assert pkg(tmp_path, "add", "../lib_a").returncode == 0
    assert pkg(tmp_path, "add", "../lib_b").returncode == 0
    assert pkg(tmp_path, "add", "../lib_a").returncode == 0
    cfg = sealc.parse_seal_toml(tmp_path / "Seal.toml")
    assert cfg["deps"] == ["../lib_a", "../lib_b"]


def test_lock_writes_json_matching_manifest(tmp_path):
    pkg(tmp_path, "init", "--name", "demo")
    pkg(tmp_path, "add", "../lib_a")
    r = pkg(tmp_path, "lock")
    assert r.returncode == 0, r.stderr
    lock = json.loads((tmp_path / "Seal.lock").read_text())
    cfg = sealc.parse_seal_toml(tmp_path / "Seal.toml")
    assert lock == {
        "name": "demo",
        "version": cfg.get("version", "0.0.0"),
        "deps": ["../lib_a"],
    }


def test_status_before_and_after_lock(tmp_path):
    pkg(tmp_path, "init", "--name", "demo")
    r = pkg(tmp_path, "status")
    assert r.returncode == 0 and r.stdout.splitlines()[0].startswith("demo ")
    assert "lock: (none)" in r.stdout
    pkg(tmp_path, "lock")
    assert '"name": "demo"' in pkg(tmp_path, "status").stdout


@pytest.mark.parametrize("sub", ["add", "lock", "status"])
def test_commands_need_a_manifest(tmp_path, sub):
    args = [sub, "x"] if sub == "add" else [sub]
    r = pkg(tmp_path, *args)
    assert r.returncode != 0
    assert "no Seal.toml" in (r.stderr + r.stdout)
    assert not (tmp_path / "Seal.toml").exists()


def test_missing_subcommand_is_an_error(tmp_path):
    pkg(tmp_path, "init", "--name", "demo")
    r = subprocess.run(
        [sys.executable, str(SEAL / "sealc.py"), "pkg"],
        check=False,
        capture_output=True,
        text=True,
        cwd=tmp_path,
    )
    assert r.returncode != 0
