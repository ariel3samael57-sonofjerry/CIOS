#!/usr/bin/env python3
"""Pre-merge gate for Reptilian sandboxed egress-proof artifacts.

A PR that touches docs/reptilian-live-node-test-2026-12-07/ must include the
raw proof logs in the same diff, and those logs must contain decisive PASS
lines. A report-only proof diff is rejected.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

PROOF_DIR = Path("docs/reptilian-live-node-test-2026-12-07")
REQUIRED_LOGS = ["build.log", "egress-probe.log", "ss.log"]
REPORT = "report.md"


def fail(msg: str) -> int:
    print(f"REPTILIAN_EGRESS_GATE=FAIL {msg}")
    return 1


def git_changed(root: Path, base: str | None, head: str | None, staged: bool) -> list[str]:
    if staged:
        cmd = ["git", "diff", "--cached", "--name-only"]
    elif base and head:
        cmd = ["git", "diff", "--name-only", f"{base}...{head}"]
    else:
        return []
    proc = subprocess.run(cmd, cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        print(proc.stderr.strip(), file=sys.stderr)
        raise SystemExit(fail("git diff failed"))
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def read_required(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(fail(f"missing {path.as_posix()}"))
    text = path.read_text(errors="replace")
    if not text.strip():
        raise SystemExit(fail(f"empty {path.as_posix()}"))
    return text


def parse_int_marker(text: str, marker: str) -> int:
    m = re.search(rf"^{re.escape(marker)}=(\d+)$", text, re.MULTILINE)
    if not m:
        raise SystemExit(fail(f"missing {marker}"))
    return int(m.group(1))


def check_build(text: str) -> int:
    if "unshare -n" not in text or "cargo test --frozen --workspace" not in text:
        raise SystemExit(fail("build.log missing sandboxed cargo test command"))
    if "EGRESS_PROOF_BUILD_EXIT=0" not in text:
        raise SystemExit(fail("build.log missing EGRESS_PROOF_BUILD_EXIT=0"))
    passed = parse_int_marker(text, "EGRESS_PROOF_TESTS_PASSED")
    failed = parse_int_marker(text, "EGRESS_PROOF_TESTS_FAILED")
    if passed <= 0:
        raise SystemExit(fail("build.log test count is not >0"))
    if failed != 0:
        raise SystemExit(fail("build.log reports failed tests"))
    if not re.search(r"test result: ok\. [1-9]\d* passed", text):
        raise SystemExit(fail("build.log missing passing test result line"))
    return passed


def check_egress(text: str) -> str:
    if "EGRESS_PROBE_TARGET=1.1.1.1:443" not in text:
        raise SystemExit(fail("egress-probe.log missing target"))
    if "EGRESS_PROBE_RESULT=SUCCESS" in text:
        raise SystemExit(fail("egress probe succeeded; hard FAIL"))
    if "EGRESS_PROBE_RESULT=BLOCKED" not in text:
        raise SystemExit(fail("egress-probe.log missing BLOCKED result"))
    errno = parse_int_marker(text, "EGRESS_PROBE_ERRNO")
    if errno == 0:
        raise SystemExit(fail("egress-probe.log errno is 0"))
    m = re.search(r"^EGRESS_PROBE_ERROR=(.+)$", text, re.MULTILINE)
    if not m:
        raise SystemExit(fail("egress-probe.log missing error line"))
    return f"errno={errno} error={m.group(1)}"


def local_addr_is_loopback(addr: str) -> bool:
    return addr.startswith("127.0.0.1:") or addr.startswith("[::1]:") or addr.startswith("::1:")


def check_ss(text: str) -> str:
    if "=== ss node running ===" not in text:
        raise SystemExit(fail("ss.log missing node-running section"))
    listeners: list[str] = []
    node_section = text.split("=== ss node running ===", 1)[1].split("=== ss after node shutdown ===", 1)[0]
    if "127.0.0.1:18545" not in node_section:
        raise SystemExit(fail("ss.log node-running section missing 127.0.0.1:18545 listener"))
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[0] == "LISTEN":
            local = parts[3]
            listeners.append(local)
            if not local_addr_is_loopback(local):
                raise SystemExit(fail(f"ss.log non-loopback listener {local}"))
    after = text.split("=== ss after node shutdown ===", 1)[1] if "=== ss after node shutdown ===" in text else ""
    if "127.0.0.1:18545" in after:
        raise SystemExit(fail("ss.log still shows node listener after shutdown"))
    return ", ".join(listeners) if listeners else "no listeners"


def check_report(text: str) -> None:
    required = [
        "Verdict: PASS",
        "EGRESS_PROOF_TESTS_PASSED=",
        "EGRESS_PROBE_RESULT=BLOCKED",
        "127.0.0.1:18545",
        "RPC_ROUNDTRIP_RESULT=PASS",
    ]
    for needle in required:
        if needle not in text:
            raise SystemExit(fail(f"report.md missing quoted decisive line: {needle}"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--base")
    ap.add_argument("--head")
    ap.add_argument("--staged", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    changed = git_changed(root, args.base, args.head, args.staged)
    proof_prefix = PROOF_DIR.as_posix() + "/"
    touched = [p for p in changed if p.startswith(proof_prefix)]
    if changed and not touched:
        print("REPTILIAN_EGRESS_GATE=SKIP no proof artifacts touched")
        return 0
    if touched:
        changed_set = set(changed)
        for name in REQUIRED_LOGS + [REPORT]:
            if proof_prefix + name not in changed_set:
                return fail(f"proof diff missing {proof_prefix + name}")
    proof_root = root / PROOF_DIR
    build_text = read_required(proof_root / "build.log")
    egress_text = read_required(proof_root / "egress-probe.log")
    ss_text = read_required(proof_root / "ss.log")
    report_text = read_required(proof_root / REPORT)
    passed = check_build(build_text)
    egress = check_egress(egress_text)
    listeners = check_ss(ss_text)
    check_report(report_text)
    print("REPTILIAN_EGRESS_GATE=PASS")
    print(f"tests_passed={passed}")
    print(f"egress={egress}")
    print(f"listeners={listeners}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
