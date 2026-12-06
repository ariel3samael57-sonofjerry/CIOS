"""Recon module for lab-only network scanning.

Provides functionality to parse static ``.northwater.lab`` files which
contain pre‑generated network scan results.  The parser does **not**
perform any network I/O; it simply reads the file and returns a list of
host specifications.
"""

from __future__ import annotations

import ipaddress
import json
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path


def parse_northwater_lab(file_path: str | Path) -> list[tuple[str, int]]:
    """Parse a ``.northwater.lab`` file.

    The file is expected to contain one host per line in the form
    ``IP:PORT``. Blank lines and lines starting with ``#`` are ignored.

    Returns:
        A list of ``(ip, port)`` tuples.
    """
    path = Path(file_path)
    results: list[tuple[str, int]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                ip, port_str = line.split(":")
                port = int(port_str)
                results.append((ip, port))
            except ValueError:
                # Skip malformed lines silently; in a real implementation we
                # might log or raise an error.
                continue
    return results

# --- static analysis pass (job #2558) ---------------------------------------
#
# Offline only: reviews the host list parsed above. It never opens a socket,
# resolves a name or contacts a host. Findings say what in the lab file
# deserves attention before any lab exercise.

RISKY_PORTS = {
    21: "ftp (cleartext credentials)",
    23: "telnet (cleartext remote shell)",
    69: "tftp (no authentication)",
    111: "rpcbind",
    135: "msrpc",
    139: "netbios-ssn",
    445: "smb",
    161: "snmp (community strings)",
    512: "rexec",
    513: "rlogin",
    514: "rsh",
    1433: "mssql",
    2375: "docker api without tls",
    3306: "mysql",
    3389: "rdp",
    5432: "postgresql",
    5900: "vnc",
    6379: "redis (often unauthenticated)",
    9200: "elasticsearch http",
    11211: "memcached",
    27017: "mongodb",
}

SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2, "info": 3}


@dataclass(frozen=True)
class Finding:
    severity: str  # high, medium, low, info
    kind: str      # invalid_ip, invalid_port, out_of_scope, duplicate, risky_service, summary
    target: str
    detail: str


def _in_lab_scope(ip: ipaddress._BaseAddress) -> bool:
    """Private, loopback, link-local or documentation ranges only."""
    if ip.is_private or ip.is_loopback or ip.is_link_local:
        return True
    doc_nets = ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24", "2001:db8::/32")
    return any(ip in ipaddress.ip_network(n) for n in doc_nets if ip.version == ipaddress.ip_network(n).version)


def analyze(hosts: list[tuple[str, int]]) -> list[Finding]:
    """Static analysis of parsed ``(ip, port)`` entries; sorted by severity."""
    findings: list[Finding] = []
    counts = Counter(hosts)
    for (ip_s, port), n in counts.items():
        target = f"{ip_s}:{port}"
        if n > 1:
            findings.append(Finding("low", "duplicate", target, f"listed {n} times"))
        try:
            ip = ipaddress.ip_address(ip_s.strip())
        except ValueError:
            findings.append(Finding("medium", "invalid_ip", target, "not an IPv4/IPv6 address"))
            continue
        if not 1 <= port <= 65535:
            findings.append(Finding("medium", "invalid_port", target, "port outside 1-65535"))
            continue
        if not _in_lab_scope(ip):
            findings.append(Finding("high", "out_of_scope", target,
                                    "public address in a lab file; remove it, lab work is private-range only"))
        if port in RISKY_PORTS:
            findings.append(Finding("medium", "risky_service", target, RISKY_PORTS[port]))
    distinct = {h for h, _ in counts}
    findings.append(Finding("info", "summary", "*",
                            f"{len(hosts)} entries, {len(counts)} unique, {len(distinct)} hosts"))
    findings.sort(key=lambda f: (SEVERITY_ORDER[f.severity], f.kind, f.target))
    return findings


def analyze_file(file_path: str | Path) -> list[Finding]:
    return analyze(parse_northwater_lab(file_path))


def _self_test() -> None:
    hosts = [("10.0.0.5", 22), ("10.0.0.5", 23), ("10.0.0.5", 23), ("8.8.8.8", 80),
             ("10.0.0.300", 80), ("192.168.1.2", 70000), ("fd00::1", 6379)]
    f = analyze(hosts)
    kinds = Counter(x.kind for x in f)
    assert kinds == {"risky_service": 2, "duplicate": 1, "out_of_scope": 1,
                     "invalid_ip": 1, "invalid_port": 1, "summary": 1}, kinds
    assert f[0].severity == "high" and f[0].target == "8.8.8.8:80"
    assert analyze([])[0].kind == "summary"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["test"]:
        _self_test()
        print("recon static analysis self-test: ok")
        return 0
    if len(args) == 2 and args[0] == "analyze":
        f = analyze_file(args[1])
        print(json.dumps([asdict(x) for x in f], indent=2))
        return 1 if any(x.severity == "high" for x in f) else 0
    print("usage: recon.py test | recon.py analyze FILE.northwater.lab", file=sys.stderr)
    return 2


__all__ = ["RISKY_PORTS", "Finding", "analyze", "analyze_file", "main", "parse_northwater_lab"]

if __name__ == "__main__":
    sys.exit(main())
