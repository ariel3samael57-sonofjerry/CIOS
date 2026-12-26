#!/usr/bin/env python3
"""Standalone host gate for manual local merges. Faithful copy of worker.py host_gate(),
parameterized by worktree dir (argv[1]) and run dir (argv[2]). Host build/test only.
Never QEMU, never boots an image.

Speed: compiles the kernel sources in parallel (4 workers, one per vCPU),
through ccache, at -O0 (compile check only; the real build still uses -O2).
"""
import re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NICE = ["nice", "-n", "15"]
WORK = Path(sys.argv[1])
RUN = Path(sys.argv[2])
RUN.mkdir(parents=True, exist_ok=True)
HOME = Path.home()
NWORKERS = 4
CC = ["ccache", "cc"] if shutil.which("ccache") else ["cc"]

def sh(cmd, cwd=None, timeout=1800):
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=timeout)

logs = []; ok = True
mk = sh(["make", "-pn", "x86_64"], cwd=WORK, timeout=120).stdout
srcs = re.search(r"^C_SRCS := (.*)$", mk, re.M).group(1).split()
cflags = re.search(r"^CFLAGS := (.*)$", mk, re.M).group(1).replace("$(BUILD_X)", "build/x86_64").split()
# -O0 for the gate (compile check only); drop any -O level the Makefile sets.
cflags = ["-O0" if re.match(r"^-O[0-9s]?$", t) or t == "-Ofast" else t for t in cflags]
if "-O0" not in cflags:
    cflags.insert(0, "-O0")

def compile_one(s):
    out = "/tmp/cq-hostgate-%s.o" % re.sub(r"[^A-Za-z0-9_.-]", "_", s)
    r = sh(NICE + CC + cflags + ["-c", s, "-o", out], cwd=WORK, timeout=300)
    return (s, r.returncode, r.stderr)

todo = [s for s in srcs if s != "kernel/evolve.c"]
bad = []
with ThreadPoolExecutor(max_workers=NWORKERS) as ex:
    for s, rc, err in ex.map(compile_one, todo):
        if rc:
            bad.append(s); logs.append(err[-1500:])
logs.append("host freestanding compile: %d ok, %d failed %s" % (len(todo) - len(bad), len(bad), bad))
ok &= not bad
tests = ["tests/ena-desc.sh", "tests/update-sig.sh"]
if (WORK / "tests/ip-checksum.sh").exists():
    tests.append("tests/ip-checksum.sh")
py = ["contrib/seal/tests/test_cios_journal.py", "contrib/seal/tests/test_sealc_regression.py",
      "contrib/reptilian/tests/test_cios_journal.py", "contrib/ai-lang/tests/test_cios_journal.py"]
for t in tests:
    r = sh(NICE + ["sh", t], cwd=WORK, timeout=600)
    logs.append("%s: rc=%d %s" % (t, r.returncode, (r.stdout + r.stderr).strip()[-300:])); ok &= r.returncode == 0
for t in py:
    r = sh(NICE + ["python3", t], cwd=WORK, timeout=600)
    logs.append("%s: rc=%d" % (t, r.returncode)); ok &= r.returncode == 0
sky_py = HOME / "cios/skynet/.venv/bin/python"
if (WORK / "lang/skynet").is_dir() and sky_py.exists():
    r = sh(NICE + [str(sky_py), "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=WORK / "lang/skynet", timeout=900)
    lines = r.stdout.strip().splitlines()
    tail = lines[-1] if lines else "(no output)"
    logs.append("lang/skynet pytest: rc=%d %s" % (r.returncode, tail)); ok &= r.returncode == 0
sh(["rm", "-rf", str(WORK / "build")], timeout=60)
(RUN / "host-gate.log").write_text("\n".join(logs) + "\n")
print("\n".join(logs))
print("HOST GATE:", "GREEN" if ok else "RED")
sys.exit(0 if ok else 1)
