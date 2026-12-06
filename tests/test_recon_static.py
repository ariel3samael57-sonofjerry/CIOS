"""Job #2558: Recon static analysis pass (offline lab files only)."""

import json
import pathlib
import socket
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import recon

LAB = """# lab scan, pre-generated
10.1.0.10:22
10.1.0.10:445
10.1.0.10:445
172.16.5.4:3389
192.168.7.20:8080
203.0.113.9:443
1.1.1.1:53
10.1.0.999:80
10.1.0.11:0
bogus line
"""


@pytest.fixture
def lab(tmp_path):
    p = tmp_path / "scan.northwater.lab"
    p.write_text(LAB, encoding="utf-8")
    return p


def test_parse_unchanged(lab):
    hosts = recon.parse_northwater_lab(lab)
    assert ("10.1.0.10", 22) in hosts
    assert len(hosts) == 9  # "bogus line" skipped as before


def test_findings(lab):
    f = recon.analyze_file(lab)
    by = {}
    for x in f:
        by.setdefault(x.kind, set()).add(x.target)
    assert by["out_of_scope"] == {"1.1.1.1:53"}  # 203.0.113.0/24 is documentation space
    assert by["duplicate"] == {"10.1.0.10:445"}
    assert by["risky_service"] == {"10.1.0.10:445", "172.16.5.4:3389"}
    assert by["invalid_ip"] == {"10.1.0.999:80"}
    assert by["invalid_port"] == {"10.1.0.11:0"}
    assert f[0].severity == "high"
    sev = [recon.SEVERITY_ORDER[x.severity] for x in f]
    assert sev == sorted(sev)
    assert f[-1].kind == "summary" and "9 entries" in f[-1].detail


def test_no_network_use(lab, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("recon static analysis must not touch the network")

    monkeypatch.setattr(socket, "socket", boom)
    monkeypatch.setattr(socket, "getaddrinfo", boom)
    monkeypatch.setattr(socket, "create_connection", boom)
    recon.analyze_file(lab)


def test_cli(lab):
    r = subprocess.run([sys.executable, str(ROOT / "recon.py"), "test"], capture_output=True, text=True, check=False)
    assert r.returncode == 0 and "ok" in r.stdout
    r = subprocess.run([sys.executable, str(ROOT / "recon.py"), "analyze", str(lab)],
                       capture_output=True, text=True, check=False)
    assert r.returncode == 1  # a high finding (public address) is present
    assert json.loads(r.stdout)[0]["kind"] == "out_of_scope"
    r = subprocess.run([sys.executable, str(ROOT / "recon.py")], capture_output=True, text=True, check=False)
    assert r.returncode == 2
