#!/usr/bin/env python3
"""One CIOS dev-queue cycle. Called by ~/cios/bin/cios-dev-cycle.sh under flock.

Skynet (~/cios/skynet/jobs/cios_dev.sky) decomposes, selects and prompts the
model. This file does the parts Skynet cannot: SQLite, context gathering,
validation, git, host build/test, GitHub PR/CI/merge, and the Drive note.
Never prints the GitHub token or the xAI key.
"""
import configparser, json, os, re, shutil, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cq
import autodebug
import scheduler
import routing
import repos_needed
import chores

HOME = Path.home()
Q = cq.QROOT
CFG = configparser.ConfigParser(); CFG.read(Q / "config.ini")
W = CFG["worker"]; GH = CFG["github"]; DR = CFG["drive"]
WORK = Q / "work/CIOS"
RUNS = Q / "runs"
SKYNET = HOME / "cios/bin/skynet"
JOB_SKY = HOME / "cios/skynet/jobs/cios_dev.sky"
MODEL = HOME / "cios/bin/cios-model"
RCLONE = HOME / "cios/bin/rclone"
NICE = ["nice", "-n", "15"]
STAMP = time.strftime("%Y-%m-%dT%H%M%S-ET")
RUN = RUNS / STAMP
LOG_LINES = []


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S %Z ") + msg
    LOG_LINES.append(line); print(line, flush=True)


def sh(cmd, cwd=None, timeout=1800, env=None, check=False):
    r = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=timeout, env=env)
    if check and r.returncode:
        raise RuntimeError(f"{cmd[:3]} rc={r.returncode}: {(r.stdout + r.stderr)[-800:]}")
    return r


def git(*a, check=True, timeout=600):
    return sh(["git", "-C", str(WORK), *a], check=check, timeout=timeout)


# ---------------- GitHub (token read here, only sent as a header) ----------------
def token():
    return Path(os.path.expanduser(GH["token_file"])).read_text().strip()


def gh(method, path, body=None):
    url = f"https://api.github.com/repos/{GH['owner']}/{GH['repo']}{path}"
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None)
    req.add_header("Authorization", "Bearer " + token())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


# ---------------- context ----------------
def extract_c_function(src, name):
    m = re.search(r"^[^\n;{}]*\b" + re.escape(name) + r"\s*\([^;{]*\)\s*\{", src, re.M)
    if not m:
        return None
    i = src.index("{", m.start()); depth = 0
    for j in range(i, len(src)):
        depth += src[j] == "{"; depth -= src[j] == "}"
        if depth == 0:
            return src[m.start():j + 1]
    return None


def repo_facts(limit):
    """Short, true facts about the tree for doc prompts (keeps tiny-model prompts small)."""
    out = [f"CIOS version {(WORK / 'VERSION').read_text().strip()}. Kernel sources in kernel/ (freestanding C11)."]
    for f in sorted((WORK / "kernel").glob("*.c")):
        if f.name.startswith("user_") or "blob" in f.name:
            continue
        first = ""
        for ln in f.read_text(errors="replace").splitlines()[:6]:
            ln = ln.strip("/* ").strip()
            if ln and not ln.startswith("#"):
                first = ln[:70]; break
        out.append(f"kernel/{f.name}: {sum(1 for _ in f.open(errors='replace'))} lines" + (f" - {first}" if first else ""))
    s = "\n".join(out)
    return s[:limit]


# ---------------- paths (fix 2026-11-17) ----------------
# Smart-contract roadmap jobs carried descriptive targets such as
# "~/cios/skynet v0.1.1 web3 stdlib/hashing". The model copied them into
# "+++ b/cios/skynet v0.1.1 ..." and the file list was split on whitespace,
# giving pathspec 'cios/skynet' and '/' (outside repository).
TARGET_MAP = [
    (re.compile(r"^~?/?(?:home/ec2-user/)?cios/skynet\b[^/]*?web3 stdlib/?(.*)$"), "lang/skynet/skynet/web3/", "skynet"),
    (re.compile(r"^contrib/ai-lang \([^)]*\)/?(.*)$"), "contrib/ai-lang/", "ai-lang"),
]
LANG_HINT = {
    "skynet": ("The Skynet language is implemented in Python under lang/skynet/skynet/ "
               "(lexer.py, parser.py, evaluator.py, stdlib_ai.py, stdlib_fs.py). Write a small pure-Python "
               "module under lang/skynet/skynet/web3/ and a pytest file under lang/skynet/tests/. "
               "Use only the Python standard library. Paths must have no spaces."),
    "ai-lang": "AI lang lives in contrib/ai-lang/. Paths must have no spaces.",
}


def normalize_target(spec):
    """Return (spec, lang) with a real repo-relative target path."""
    if not isinstance(spec, dict):
        return spec, ""
    t = (spec.get("target") or "").strip()
    for rx, base, lang in TARGET_MAP:
        m = rx.match(t)
        if m:
            rest = re.sub(r"[^A-Za-z0-9_./-]+", "_", (m.group(1) or "").strip("/ ")) or "lib"
            if lang == "skynet":
                if rest.startswith("tests/"):
                    new = "lang/skynet/tests/test_web3_" + re.sub(r"\.py$", "", rest.split("/", 1)[1]).replace("/", "_").replace("-", "_") + ".py"
                elif rest.startswith("docs/"):
                    new = "lang/skynet/docs/web3-" + re.sub(r"\.md$", "", rest.split("/", 1)[1]).replace("/", "-") + ".md"
                elif rest.startswith("templates/"):
                    new = "lang/skynet/web3/templates/" + rest.split("/", 1)[1]
                elif rest.endswith(".md"):
                    new = "lang/skynet/docs/web3-" + rest.replace("/", "-")
                else:
                    mod = rest[:-3] if rest.endswith(".py") else rest
                    new = base + mod.replace("-", "_") + ".py"
            else:
                new = base + rest
            spec = dict(spec, target=new)
            spec["detail"] = ((spec.get("detail") or "") + " " + LANG_HINT[lang]).strip()
            return spec, lang
    return spec, ""


def safe_relpath(p):
    """Repo-relative path from model output, or None if unsafe."""
    p = (p or "").strip().strip('"').replace("\\", "/")
    if not p or p in ("/dev/null", "/", "."):
        return None
    p = re.sub(r"^(?:a|b)/", "", p) if re.match(r"^(?:a|b)/", p) else p
    p = p.lstrip("/")
    while p.startswith("./"):
        p = p[2:]
    if not p or any(part in ("..", "") for part in p.split("/")) or re.search(r"\s", p):
        return None
    try:
        (WORK / p).resolve().relative_to(WORK.resolve())
    except Exception:
        return None
    return p


def changed_files():
    """NUL-separated list of modified + untracked paths (spaces safe)."""
    out = []
    for args in (["diff", "--name-only", "-z"], ["ls-files", "-z", "--others", "--exclude-standard"]):
        for f in git(*args).stdout.split("\0"):
            if f and f not in out:
                out.append(f)
    bad = [f for f in out if safe_relpath(f) != f]
    if bad:
        raise Junk("unsafe or space-containing paths in model output: " + ", ".join(bad)[:200])
    return out


def gather(job, tier):
    spec = json.loads(job["spec"]); kind = job["kind"]
    limit = 2400 if tier == "tiny" else 24000
    if kind == "test_vectors":
        src = (WORK / spec["source"]).read_text()
        fn = extract_c_function(src, spec["function"])
        if not fn:
            raise RuntimeError(f"function {spec['function']} not found in {spec['source']}")
        return fn[:limit]
    if kind == "doc":
        ctx = repo_facts(limit)
        for c in spec.get("context", []):
            p = WORK / c
            if p.is_file():
                ctx += "\n--- " + c + "\n" + p.read_text(errors="replace")[:600]
        return ctx[:limit]
    parts = []
    t = WORK / spec.get("target", "")
    if t.is_file():
        parts.append(f"--- {spec['target']}\n" + t.read_text(errors="replace"))
    for c in spec.get("context", []):
        p = WORK / c
        if p.is_file():
            parts.append(f"--- {c}\n" + p.read_text(errors="replace"))
    return "\n".join(parts)[:limit] or "(target file does not exist yet; create it)"


# ---------------- Skynet ----------------
def write_meta(d):
    (RUNS / "current.meta").write_text("".join(f"{k}={str(v).replace(chr(10), ' ').replace(chr(13), ' ')}\n" for k, v in d.items()))
    (RUN / f"meta-{d['phase']}.txt").write_text((RUNS / "current.meta").read_text())


def skynet(timeout=1500, chain=None):
    env = dict(os.environ, SKYNET_FS_WRITE_ROOT=str(RUNS), SKYNET_LLM_BIN=str(MODEL),
               SKYNET_LLM_TIMEOUT=str(int(CFG["model"].get("timeout_sec", "600")) + 60))
    if chain:
        env["CIOS_BACKEND_CHAIN"] = chain
    r = sh([str(SKYNET), str(JOB_SKY)], env=env, timeout=timeout)
    (RUN / "skynet.log").open("a").write(r.stdout + r.stderr)
    if r.returncode:
        raise RuntimeError("Skynet driver failed: " + (r.stdout + r.stderr)[-600:])


def plan(c, tier):
    for rnd in range(2):
        cq.export_snapshot(c, RUN / "snapshot.tsv", tier)
        cq.export_units(c, RUN / "units.tsv")
        pp = RUN / f"plan{rnd}.tsv"
        write_meta({"phase": "plan", "tier": tier, "snapshot": RUN / "snapshot.tsv", "units": RUN / "units.tsv", "plan_path": pp})
        skynet(timeout=600)
        text = pp.read_text()
        made = cq.apply_children(c, pp)
        if made:
            log(f"Skynet decomposed parents into {made} S jobs"); c.commit(); continue
        run = None
        for line in text.splitlines():
            p = line.split("\t")
            if p[0] == "BLOCK":
                cq.set_state(c, int(p[1]), "blocked-needs-bigger-model", result=p[2] if len(p) > 2 else "")
                log(f"blocked #{p[1]}: {p[2] if len(p) > 2 else ''}")
            elif p[0] == "RUN" and run is None:
                run = int(p[1])
        c.commit()
        return run
    return None


# ---------------- handlers: return list of changed paths ----------------
def rfc1071(b):
    if len(b) % 2: b = b + b"\0"
    s = sum((b[i] << 8) | b[i + 1] for i in range(0, len(b), 2))
    while s >> 16: s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF


REFS = {"rfc1071": rfc1071}

IPCSUM_SH = """#!/bin/sh
# Host test for ip_checksum (kernel/ipv4.c). The function body is extracted
# from the kernel source at test time, so the test always checks the real code.
# Vectors: tests/ip-checksum.vectors (proposed by the CIOS dev queue's model,
# kept only where they matched both the kernel and an RFC 1071 reference).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p build
python3 - kernel/ipv4.c tests/ip-checksum.vectors build/ip-checksum-test.c <<'PY'
import re, sys
src = open(sys.argv[1]).read()
m = re.search(r"^uint16_t ip_checksum\\(const void \\*data, uint32_t len\\) \\{", src, re.M)
assert m, "ip_checksum not found in kernel/ipv4.c"
i = src.index("{", m.start()); d = 0
for j in range(i, len(src)):
    d += src[j] == "{"; d -= src[j] == "}"
    if d == 0: break
fn = src[m.start():j + 1]
cases = []
for ln in open(sys.argv[2]):
    ln = ln.split("#")[0].strip()
    if not ln: continue
    hx, exp = [x.strip() for x in ln.split("=>")]
    data = ", ".join("0x" + hx[k:k + 2] for k in range(0, len(hx), 2)) or "0"
    cases.append((data, len(hx) // 2, exp, hx))
out = ["#include <stdint.h>", "#include <stdio.h>", fn, "int main(void) {", "  int bad = 0;"]
for n, (data, ln, exp, hx) in enumerate(cases):
    out.append(f"  {{ static const uint8_t v[] = {{ {data} }}; uint16_t g = ip_checksum(v, {ln}u);")
    out.append(f"    if (g != {exp}) {{ printf(\\"FAIL {hx}: got 0x%04x want {exp}\\\\n\\", g); bad = 1; }} }}")
out += [f'  if (!bad) printf("ip-checksum: ok ({len(cases)} vectors)\\\\n");', "  return bad;", "}"]
open(sys.argv[3], "w").write("\\n".join(out) + "\\n")
PY
cc -std=c11 -Wall -Wextra -Werror -o build/ip-checksum-test build/ip-checksum-test.c
./build/ip-checksum-test
"""


def h_test_vectors(job, reply):
    spec = json.loads(job["spec"])
    ref = REFS.get(spec.get("reference", ""))
    if spec.get("function") != "ip_checksum" or not ref:
        raise Junk("no harness registered for this function yet; needs a bigger model to write one")
    good, notes = [], []
    for ln in reply.splitlines():
        m = re.search(r"\b([0-9a-fA-F]{2,64})\s*=>\s*(0x[0-9a-fA-F]{1,4})\b", ln)
        if not m:
            continue
        hx, exp = m.group(1).lower(), int(m.group(2), 16)
        if len(hx) % 2:
            notes.append(f"{hx}: odd hex digits, dropped"); continue
        want = ref(bytes.fromhex(hx))
        if want == exp:
            good.append((hx, exp))
        else:
            notes.append(f"{hx}: model said 0x{exp:04x}, RFC 1071 says 0x{want:04x}, dropped")
    good = list(dict.fromkeys(good))
    (RUN / "vector-check.txt").write_text("\n".join([f"kept {h} => 0x{e:04x}" for h, e in good] + notes) + "\n")
    if len(good) < 3 or not any(len(h) // 2 % 2 for h, _ in good):
        raise Junk(f"model produced {len(good)} correct vectors (need 3 incl. one odd-length); {len(notes)} wrong or malformed")
    (WORK / "tests/ip-checksum.vectors").write_text(
        "# input-hex => expected ip_checksum. Proposed by the CIOS dev queue model, verified against RFC 1071.\n" +
        "".join(f"{h} => 0x{e:04x}\n" for h, e in good))
    t = WORK / "tests/ip-checksum.sh"; t.write_text(IPCSUM_SH); t.chmod(0o755)
    wf = WORK / ".github/workflows/build.yml"; y = wf.read_text()
    if "ip-checksum.sh" not in y:
        anchor = "        run: ./tests/ena-desc.sh\n"
        assert anchor in y
        y = y.replace(anchor, anchor + "      - name: IP checksum tests\n        run: ./tests/ip-checksum.sh\n", 1)
        wf.write_text(y)
    return ["tests/ip-checksum.vectors", "tests/ip-checksum.sh", ".github/workflows/build.yml"], f"{len(good)} vectors kept"


def h_doc(job, reply):
    spec = json.loads(job["spec"]); target = spec["target"]
    text = reply.strip()
    text = re.sub(r"^```\w*\n|\n```$", "", text).strip()
    words = text.split()
    lines = [l for l in text.splitlines() if l.strip()]
    if not text.startswith("## "):
        m = re.search(r"^## .+", text, re.M)
        if not m:
            raise Junk("no '## ' heading")
        text = text[m.start():]
    if not 100 <= len(words) <= 450:
        raise Junk(f"{len(words)} words (want 100-450)")
    if len(set(lines)) < 0.8 * len(lines):
        raise Junk("repetitive output")
    for path in set(re.findall(r"\b((?:kernel|arch|boot|tools|tests|userland|docs)/[\w./-]+\.\w+)", text)):
        if not (WORK / path).exists():
            raise Junk(f"mentions a file that does not exist: {path}")
    if "```" in text or re.search(r"[^\x00-\x7f\u2013\u2014\u2018\u2019\u201c\u201d]", text):
        raise Junk("code fences or odd characters")
    p = WORK / target; p.parent.mkdir(parents=True, exist_ok=True)
    head = text.splitlines()[0].strip()
    banner = f"<!-- drafted by the CIOS dev queue (job #{job['id']}, model tier {TIER}); needs human review -->\n"
    if p.exists():
        if head in p.read_text():
            raise Junk("section already present")
        p.write_text(p.read_text().rstrip() + "\n\n" + banner + text + "\n")
    else:
        p.write_text(f"# {Path(target).stem.replace('-', ' ').title()}\n\n" + banner + text + "\n")
    return [target], f"{len(words)} words"


def _clean_diff(reply):
    """Extract a unified diff and recount hunk headers so git apply can use it.

    Models often emit a valid-looking patch whose @@ counts do not match the
    body (this produced 'corrupt patch at line N' after 'model replied').
    """
    text = reply.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"(?m)^```(?:diff)?\s*$", "", text)
    text = re.sub(r"(?m)^```\s*$", "", text)
    m = re.search(r"(?m)^(diff --git .*|--- (?:a/|/dev/null).*)", text)
    if not m:
        return None
    diff = text[m.start():]
    # Drop trailing prose after a closing fence already stripped.
    lines = [ln if ln.endswith("\n") else ln + "\n" for ln in diff.splitlines()]
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("@@"):
            body, j = [], i + 1
            while j < len(lines):
                s = lines[j]
                if s.startswith("@@") or s.startswith("diff --git") or s.startswith("index "):
                    break
                if s.startswith("--- ") and (s.startswith("--- a/") or s.startswith("--- /dev/null")):
                    break
                if s.startswith("\\"):
                    body.append(s); j += 1; continue
                if s.startswith((" ", "+", "-")):
                    body.append(s); j += 1; continue
                if s.strip() == "":
                    body.append(" \n"); j += 1; continue
                break
            old_n = sum(1 for s in body if s.startswith((" ", "-")))
            new_n = sum(1 for s in body if s.startswith((" ", "+")))
            hm = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@(.*)", ln.rstrip("\n"))
            if hm and (old_n or new_n):
                ln = "@@ -%s,%d +%s,%d @@%s\n" % (hm.group(1), old_n, hm.group(2), new_n, hm.group(3))
            out.append(ln if ln.endswith("\n") else ln + "\n")
            out.extend(body)
            i = j
            continue
        out.append(ln if ln.endswith("\n") else ln + "\n")
        i += 1
    if out and not out[-1].endswith("\n"):
        out[-1] += "\n"
    return "".join(out)


def _sanitize_diff_paths(diff):
    """Rewrite ---/+++/diff --git paths to safe a/ b/ paths; drop index lines (fake blobs)."""
    src = diff.splitlines(keepends=True)
    out = []
    for i, ln in enumerate(src):
        if ln.startswith("index "):
            continue  # model-invented blob ids force a failing 3-way merge
        is_old = ln.startswith("--- ") and i + 1 < len(src) and src[i + 1].startswith("+++ ")
        is_new = ln.startswith("+++ ") and i > 0 and src[i - 1].startswith("--- ")
        if is_old or is_new:
            path = ln[4:].rstrip("\n").split("\t")[0].strip()
            if path != "/dev/null":
                rp = safe_relpath(path)
                if rp is None:
                    raise Junk("unsafe path in diff: " + path[:120])
                ln = "%s %s/%s\n" % (ln[:3], "a" if is_old else "b", rp)
        elif ln.startswith("diff --git "):
            parts = ln.split()
            a, b = (safe_relpath(parts[2]), safe_relpath(parts[3])) if len(parts) == 4 else (None, None)
            if a is None or b is None:
                raise Junk("unsafe path in diff header: " + ln[:120].strip())
            ln = "diff --git a/%s b/%s\n" % (a, b)
        out.append(ln)
    return "".join(out)


def _diff_targets(diff):
    return [l[6:].strip() for l in diff.splitlines() if l.startswith("+++ b/")]


def _new_file_fallback(diff):
    """For '--- /dev/null' hunks, write the + lines directly."""
    files, cur, buf = [], None, []
    lines = diff.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("--- "):
            if cur and buf is not None:
                files.append((cur, buf))
            cur, buf = None, None
            if ln.strip() == "--- /dev/null" and i + 1 < len(lines) and lines[i + 1].startswith("+++ b/"):
                cur, buf = lines[i + 1][6:].strip(), []
        elif cur is not None and buf is not None and ln.startswith("+") and not ln.startswith("+++ "):
            buf.append(ln[1:])
    if cur and buf is not None:
        files.append((cur, buf))
    done = []
    for path, body in files:
        rp = safe_relpath(path)
        if rp is None or (WORK / rp).exists() or not body:
            return []
        (WORK / rp).parent.mkdir(parents=True, exist_ok=True)
        (WORK / rp).write_text("\n".join(body) + "\n")
        done.append(rp)
    return done


def _whole_file_fallback(job, reply, max_lines=400):
    """Accept a complete replacement of a small target file from a fenced block."""
    spec = json.loads(job["spec"] or "{}")
    target = safe_relpath(spec.get("target", ""))
    if not target:
        return []
    blocks = re.findall(r"```[^\n]*\n(.*?)\n```", reply, re.S)
    blocks = [b for b in blocks if not re.search(r"(?m)^(@@ |\+\+\+ |--- a/)", b)]
    if not blocks:
        return []
    body = max(blocks, key=len)
    p = WORK / target
    old = p.read_text(errors="replace") if p.exists() else ""
    if old and len(old.splitlines()) > max_lines:
        return []
    if len(body.splitlines()) < 3 or (old and len(body) < 0.5 * len(old)):
        return []  # refuse truncated rewrites
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body.rstrip("\n") + "\n")
    return [target]


def h_patch(job, reply):
    """Apply model output. Order: git apply, --recount/whitespace fix, -p0,
    3-way, fuzzy patch(1), new-file write, whole-file replacement (small files)."""
    diff = _clean_diff(reply)
    if not diff or not re.search(r"(?m)^(diff --git |--- )", diff):
        files = _whole_file_fallback(job, reply)
        if files:
            return files, "whole-file replacement applied"
        raise Junk("reply has no unified diff")
    diff = _sanitize_diff_paths(diff)
    pf = RUN / "model.patch"; pf.write_text(diff)
    last_err = ""
    for args in (
        ["apply", "--check", "--whitespace=nowarn", str(pf)],
        ["apply", "--check", "--recount", "--whitespace=fix", str(pf)],
        ["apply", "--check", "--recount", "--whitespace=fix", "--ignore-whitespace", "-C1", str(pf)],
        ["apply", "--check", "--3way", "--whitespace=nowarn", str(pf)],
    ):
        r = git(*args, check=False)
        if r.returncode == 0:
            apply_args = [a for a in args if a != "--check"]
            git(*apply_args)
            return changed_files(), "patch applied (%s)" % " ".join(a for a in args[2:-1] if a.startswith("-"))
        last_err = (r.stderr or r.stdout or "")[-300:]
    if shutil.which("patch"):
        r = sh(["patch", "-p1", "--fuzz=3", "--dry-run", "--batch", "--forward", "-i", str(pf)], cwd=WORK, timeout=60)
        if r.returncode == 0:
            sh(["patch", "-p1", "--fuzz=3", "--batch", "--forward", "--no-backup-if-mismatch", "-i", str(pf)], cwd=WORK, timeout=60, check=True)
            for f in WORK.rglob("*.rej"):
                f.unlink()
            for f in WORK.rglob("*.orig"):
                f.unlink()
            return changed_files(), "patch applied (fuzzy patch -p1 --fuzz=3)"
        last_err += " | patch --fuzz=3: " + (r.stdout or r.stderr or "")[-200:]
    git("checkout", "-q", "-f", "--", ".", check=False); git("clean", "-fdq", check=False)
    files = _new_file_fallback(diff)
    if files:
        return changed_files(), "new files written from diff"
    files = _whole_file_fallback(job, reply)
    if files:
        return changed_files(), "whole-file replacement applied"
    (RUN / "apply.err").write_text(last_err)
    raise Junk("diff does not apply: " + last_err)



def h_toolchain(job, reply):
    """Install-only jobs are handled in run_one. Feature work still lands as a patch."""
    return h_patch(job, reply)


HANDLERS = {"test_vectors": h_test_vectors, "doc": h_doc, "toolchain": h_toolchain}


class _ToolchainDone(Exception):
    def __init__(self, state, result):
        self.state = state; self.result = result


class Junk(Exception):
    """Model output not usable. Counts toward escalating the job to a bigger model."""


# ---------------- guards + host gate ----------------
DENY = re.compile(r"(^|/)(\.env(\..*)?|.*\.(pem|key|p12|pfx)|id_rsa|id_ed25519|authorized_keys|.*secret.*|.*credential.*|.*api_?key.*)$", re.I)


def guards(files):
    files = [f for f in files if safe_relpath(f) == f]
    if not files:
        raise Junk("no safe changed paths")
    git("add", "-A", "--", *files)
    num = git("diff", "--cached", "--numstat").stdout.splitlines()
    changed = [l.split("\t") for l in num]
    if not changed:
        raise Junk("no changes")
    if len(changed) > int(W["max_files"]):
        raise Junk(f"{len(changed)} files changed (max {W['max_files']})")
    total = 0
    for a, d, f in changed:
        if a == "-" or d == "-":
            raise RuntimeError(f"binary file refused: {f}")
        if DENY.search(f):
            raise RuntimeError(f"secret-like path refused: {f}")
        total += int(a) + int(d)
    if total > int(W["max_diff_lines"]):
        raise Junk(f"diff {total} lines (max {W['max_diff_lines']})")
    diff = git("diff", "--cached").stdout
    tok = token()
    if tok and tok in diff:
        raise RuntimeError("diff contains the GitHub token; refused")
    if re.search(r"(ghp_|github_pat_|xai-)[A-Za-z0-9_]{20,}|BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}", diff):
        raise RuntimeError("diff contains something that looks like a secret; refused")
    return total


def host_gate():
    """Host build/test only. Never QEMU, never boots an image."""
    logs = []; ok = True
    mk = sh(["make", "-pn", "x86_64"], cwd=WORK, timeout=120).stdout
    srcs = re.search(r"^C_SRCS := (.*)$", mk, re.M).group(1).split()
    cflags = re.search(r"^CFLAGS := (.*)$", mk, re.M).group(1).replace("$(BUILD_X)", "build/x86_64").split()
    bad = []
    for s in srcs:
        if s == "kernel/evolve.c":  # needs a generated update_pub.inc (signing key); covered by CI
            continue
        r = sh(NICE + ["cc", *cflags, "-c", s, "-o", "/tmp/cq-hostgate.o"], cwd=WORK, timeout=300)
        if r.returncode:
            bad.append(s); logs.append(r.stderr[-1500:])
    logs.append(f"host freestanding compile: {len(srcs) - 1 - len(bad)} ok, {len(bad)} failed {bad}")
    ok &= not bad
    tests = ["tests/ena-desc.sh", "tests/update-sig.sh"]
    if (WORK / "tests/ip-checksum.sh").exists():
        tests.append("tests/ip-checksum.sh")
    py = ["contrib/seal/tests/test_cios_journal.py", "contrib/seal/tests/test_sealc_regression.py",
          "contrib/reptilian/tests/test_cios_journal.py", "contrib/ai-lang/tests/test_cios_journal.py"]
    for t in tests:
        r = sh(NICE + ["sh", t], cwd=WORK, timeout=600)
        logs.append(f"{t}: rc={r.returncode} {(r.stdout + r.stderr).strip()[-300:]}"); ok &= r.returncode == 0
    for t in py:
        r = sh(NICE + ["python3", t], cwd=WORK, timeout=600)
        logs.append(f"{t}: rc={r.returncode}"); ok &= r.returncode == 0
    sky_py = HOME / "cios/skynet/.venv/bin/python"
    if (WORK / "lang/skynet").is_dir() and sky_py.exists():
        r = sh(NICE + [str(sky_py), "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=WORK / "lang/skynet", timeout=900)
        logs.append(f"lang/skynet pytest: rc={r.returncode} {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''}"); ok &= r.returncode == 0
    sh(["rm", "-rf", str(WORK / "build")], timeout=60)
    (RUN / "host-gate.log").write_text("\n".join(logs) + "\n")
    return ok, logs


# ---------------- PR / CI / merge ----------------
def pr_and_merge(c, job, branch, summary, gate_logs):
    git("push", "-u", "origin", f"HEAD:refs/heads/{branch}", timeout=300)
    body = (f"Opened by the CIOS dev queue on the EC2 server (job #{job['id']}, milestone {job['milestone']}).\n\n"
            f"**Task:** {job['title']}\n\n**Model tier:** {TIER} via `cios-model` (fallback chain: gemini, then groq, then openrouter, then local); Skynet `cios_dev.sky` built the prompt.\n\n"
            f"**What the model contributed:** {summary}\n\n**Host gate (no QEMU, no boot):**\n```\n" + "\n".join(gate_logs[-12:]) + "\n```\n")
    code, pr = gh("POST", "/pulls", {"title": f"[queue #{job['id']}] {job['title']}", "head": branch, "base": "main", "body": body})
    if code not in (200, 201):
        raise RuntimeError(f"PR create failed HTTP {code}: {str(pr)[:300]}")
    num, url, sha = pr["number"], pr["html_url"], pr["head"]["sha"]
    cq.set_state(c, job["id"], "running", pr_url=url, pr_number=num); c.commit()
    log(f"PR #{num} {url}")
    review_only = job["kind"] == "doc" and cq.TIERS[TIER] < cq.TIERS[W.get("auto_merge_docs_min_tier", "mid")]
    deadline = time.time() + int(W["ci_timeout_sec"])
    time.sleep(30)
    while True:
        st, summary_ci = ci_status(sha)
        if st in ("green", "red", "unreadable") or time.time() > deadline:
            break
        time.sleep(60)
    (RUN / "ci.txt").write_text(f"{st}: {summary_ci}\n")
    log(f"CI: {st}: {summary_ci}")
    if st == "unreadable":
        return "review", url, ("the server's GitHub token cannot read CI results (needs Checks: read). "
                               "PR left open; nothing merged without seeing green CI")
    if st == "pending":
        return "review", url, f"CI not finished within timeout ({summary_ci}); the next cycle re-checks"
    if st == "red":
        return "failed", url, f"CI not green: {summary_ci}"
    if review_only:
        return "review", url, f"CI green ({summary_ci}); tiny-model doc left for Ariel to review"
    return merge(num, sha, job["title"], summary_ci, url)


def ci_status(sha):
    # Actions workflow runs for this SHA. Do not use the Checks API:
    # this token cannot read Checks, and commit statuses are often empty.
    # Never merge when there are zero runs, or any run is incomplete/failed.
    # success + skipped/neutral is green if at least one run succeeded.
    code, data = gh("GET", f"/actions/runs?head_sha={sha}&per_page=100")
    if code in (401, 403, 404):
        return "unreadable", f"actions/runs HTTP {code}"
    if code != 200:
        return "unreadable", f"actions/runs HTTP {code}"
    runs = data.get("workflow_runs") or []
    summ = ", ".join(f"{r.get('name')}={r.get('conclusion') or r.get('status')}" for r in runs) or "no Actions runs yet"
    if not runs or int(data.get("total_count") or 0) == 0:
        return "pending", summ
    if any((r.get("status") or "") != "completed" for r in runs):
        return "pending", summ
    ok = {"success", "skipped", "neutral"}
    conclusions = [r.get("conclusion") for r in runs]
    if all(c in ok for c in conclusions) and any(c == "success" for c in conclusions):
        return "green", summ
    return "red", summ


def merge(num, sha, title, summary_ci, url):
    if W.getboolean("auto_merge"):
        code, m = gh("PUT", f"/pulls/{num}/merge", {"merge_method": "squash", "sha": sha,
                                                    "commit_title": f"{title} (#{num})"})
        if code == 200 and m.get("merged"):
            return "done", url, f"squash-merged {m.get('sha', '')[:7]}; CI {summary_ci}"
        return "review", url, f"merge refused HTTP {code}: {str(m)[:200]}"
    return "review", url, "auto_merge off"


# ---------------- Drive note (additive only) ----------------
def drive_note(text, name):
    f = RUN / name; f.write_text(text)
    dest = f"{DR['remote']}{DR['log_dir']}/{name}"
    r = sh(NICE + [str(RCLONE), "copyto", "--ignore-existing", str(f), dest], timeout=300)
    log(f"Drive note {'posted' if r.returncode == 0 else 'FAILED'}: {dest}" + ("" if r.returncode == 0 else " " + r.stderr[-200:]))


def sync_reviews(c):
    for j in c.execute("SELECT * FROM jobs WHERE state='review' AND pr_number IS NOT NULL").fetchall():
        code, pr = gh("GET", f"/pulls/{j['pr_number']}")
        if code != 200:
            continue
        if pr.get("merged"):
            cq.set_state(c, j["id"], "done", result="PR merged by a human"); log(f"#{j['id']} PR merged by hand -> done")
        elif pr.get("state") == "closed":
            cq.set_state(c, j["id"], "failed", result="PR closed without merge"); log(f"#{j['id']} PR closed -> failed")
        elif j["kind"] != "doc" or cq.TIERS[TIER] >= cq.TIERS[W.get("auto_merge_docs_min_tier", "mid")]:
            st, summ = ci_status(pr["head"]["sha"])
            if st == "green" and W.getboolean("auto_merge"):
                state, _, res = merge(j["pr_number"], pr["head"]["sha"], j["title"], summ, pr["html_url"])
                cq.set_state(c, j["id"], state, result=res); log(f"#{j['id']} re-checked: {res}")
            elif st == "red":
                cq.set_state(c, j["id"], "failed", result=f"CI not green: {summ}"); log(f"#{j['id']} CI red -> failed")
    cq.rollup(c); c.commit()


def open_reviews(c):
    return c.execute("SELECT COUNT(*) FROM jobs WHERE state='review'").fetchone()[0]


def mem_available_mb():
    for ln in open("/proc/meminfo"):
        if ln.startswith("MemAvailable:"):
            return int(ln.split()[1]) // 1024
    return 0




def is_kraken_job(job) -> bool:
    """Trading-bot / paper-evolve work, including history-study job #366."""
    if not job:
        return False
    if job["id"] == 366 or (job["milestone"] or "") == "KRAKEN":
        return True
    blob = (job["title"] or "") + " " + (job["spec"] or "")
    if re.search(r"skynet mesh|overlay network|onion service", blob, re.I):
        return False
    return bool(re.search(
        r"krakenbot|\bkraken\b|paper (bot|evolve|trading)|history study and new TA|"
        r"walk-forward|evolve fitness|paper-only .{0,40}(indicator|backtest|risk)",
        blob, re.I,
    ))


def load_guard_ok() -> tuple:
    g = HOME / "cios/bin/cios-load-guard"
    if not g.is_file():
        return True, "ok: load-guard missing"
    r = sh(["python3", str(g)], timeout=20)
    msg = (r.stdout or r.stderr or "").strip() or ("ok" if r.returncode == 0 else "skip: load guard failed")
    return r.returncode == 0, msg


def load_capacity(parallel: bool = False) -> dict:
    """Read CPU/RAM capacity from the load guard. Never starts work on failure."""
    try:
        import importlib.machinery, importlib.util
        path = HOME / "cios/bin/cios-load-guard"
        loader = importlib.machinery.SourceFileLoader("cios_load_guard_w", str(path))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        return mod.capacity(parallel=parallel)
    except Exception:
        ok, msg = load_guard_ok()
        return {"ok": ok, "allow_parallel": False, "reasons": [] if ok else [msg]}


def ready_jobs(c, tier):
    ranks = {"tiny": 0, "mid": 1, "large": 2}
    tr = ranks.get(tier or "tiny", 0)
    tnow = time.time()
    out = []
    for row in c.execute(
        "SELECT * FROM jobs WHERE state='pending' AND paused=0 AND next_try_at<=? "
        "ORDER BY morder, COALESCE(parent_id,id), seq, id",
        (tnow,),
    ):
        if ranks.get(row["min_model"] or "tiny", 0) > tr:
            continue
        if not cq.deps_done(c, row):
            continue
        out.append(row)
    return out


def alternate_jid(c, planned, tier):
    """Pick the next job by alternating krakenbot and everything else.

    last_run_kind=kraken -> prefer a non-bot job; otherwise prefer a bot job.
    If the preferred side has no ready job, fall back to the other side (or the
    planned id). This is a 50/50 mix, not "run every bot job first".
    """
    last = cq.meta_get(c, "last_run_kind", "") or ""
    want_kraken = last != "kraken"
    jobs = ready_jobs(c, tier)
    kraken = [j for j in jobs if is_kraken_job(j)]
    other = [j for j in jobs if not is_kraken_job(j)]
    preferred, fallback = (kraken, other) if want_kraken else (other, kraken)
    pick = preferred[0] if preferred else (fallback[0] if fallback else None)
    if pick is None:
        return planned
    if planned and pick["id"] != planned:
        log("alternate pick: wanted %s (last=%s) -> #%s instead of planned #%s" % (
            "kraken" if want_kraken else "other", last or "none", pick["id"], planned))
    else:
        log("alternate pick: #%s (%s) last=%s" % (
            pick["id"], "kraken" if is_kraken_job(pick) else "other", last or "none"))
    return pick["id"]


def usage_summary():
    """Backend counts for today from the usage file. Never includes keys."""
    path = HOME / "cios/state/model-usage.json"
    try:
        data = json.loads(path.read_text())
    except Exception:
        return "usage n/a"
    parts = []
    caps = {b: CFG["model"].get(f"{b}_daily_cap", "?") for b in ("gemini", "groq", "openrouter", "github", "github-hard")}
    for b in ("gemini", "groq", "openrouter", "github", "github-hard", "local"):
        rec = data.get(b) or {}
        if not rec:
            continue
        cap = caps.get(b)
        parts.append(f"{b} {rec.get('day','?')} {rec.get('count',0)}" + (f"/{cap}" if cap else ""))
    return "usage " + " ".join(parts) if parts else "usage none"


def caps_ok():
    """True if cios-model still has a backend that can run under the daily caps."""
    b = sh([str(MODEL), "--backend"]).stdout.strip()
    return bool(b)




def _split_failed_job(c, job, diag):
    title = job["title"]
    spec = json.loads(job["spec"] or "{}")
    for i, suffix in enumerate(("(part A: smaller slice)", "(part B: remainder)")):
        cq.add_job(c, title=("%s %s" % (title, suffix))[:180], size="S",
                   min_model=job["min_model"] or "tiny", kind=job["kind"] or "code",
                   milestone=job["milestone"] or "M0", morder=job["morder"] or 0,
                   parent_id=job["id"], seq=i + 1,
                   spec={**spec, "detail": (spec.get("detail") or title) + " " + suffix + " Keep the change small.",
                         "source": "auto-debug-split"},
                   state="pending")
    cq.set_state(c, job["id"], "split", result="auto-debug split after " + (diag.get("class") or "failure"))
    c.commit()


def maybe_autodebug(c, job, state, url, result):
    """One in-cycle debug attempt. Easy failures use local first; mid/hard use quota-ranked remotes."""
    jid = job["id"]
    if chores.rate_limit_only(result or ""):
        log("auto-debug skipped: rate-limit/infra failure #%s" % jid)
        return state, url, result
    if autodebug.debug_attempts(c, jid) >= autodebug.MAX_DEBUG:
        cq.set_state(c, jid, "needs-review", result="needs-review after 3 debug tries: " + (result or "")[:400])
        c.commit()
        log("#%s -> needs-review (3 debug tries exhausted)" % jid)
        return "needs-review", url, "needs-review after 3 debug tries: " + (result or "")[:400]
    ok, gmsg = autodebug.load_guard_ok()
    if not ok:
        log("auto-debug skipped: " + gmsg)
        return state, url, result
    chain = routing.chain_for_job(job, sh, "debug")
    if not routing.is_easy_job(job) and not chain:
        log("auto-debug skipped: remotes at cap for mid/hard #%s" % jid)
        return state, url, result
    n = autodebug.bump_debug_attempts(c, jid)
    bundle = autodebug.collect(str(RUN), result=result, title=job["title"])
    (RUN / "debug-bundle.md").write_text(bundle)
    log("auto-debug #%s try %d/%d class-heuristic=%s chain=%s" % (
        jid, n, autodebug.MAX_DEBUG, autodebug.classify_heuristic(bundle, result), chain or "none"))
    diag = autodebug.diagnose(bundle, chain, result=result)
    autodebug.record_pattern(diag["class"], autodebug.hint_for(diag["class"], diag["fix"]), jid)
    log("auto-debug #%s class=%s fix=%s err=%s" % (jid, diag["class"], diag["fix"], (diag.get("error") or "")[:120]))
    applied = False
    if diag.get("patch") and diag["fix"] in ("regenerated patch", "CI fix PR"):
        try:
            git("checkout", "-q", "-f", "main", check=False); git("clean", "-fdq", check=False)
            branch = f"ec2/q-{jid}-{job['slug']}"[:80]
            git("checkout", "-q", "-B", branch)
            files, summary = h_patch(job, diag["patch"])
            lines = guards(files)
            ok, gate = host_gate()
            if not ok:
                raise Junk("host gate failed: " + "; ".join(l for l in gate if "rc=0" not in l)[:400])
            git("-c", "user.name=CIOS CENTCOMM (EC2)", "-c", "user.email=ariel3samael57-sonofjerry@users.noreply.github.com",
                "commit", "-q", "-m", job["title"] + "\n\nCIOS auto-debug job #%s (%s). %s." % (jid, diag["class"], summary))
            state, url, result = pr_and_merge(c, job, branch, "auto-debug %s (%s diff lines)" % (diag["class"], lines), gate)
            applied = state in ("done", "review")
            # Persist the outcome: before 2026-11-17 a merged auto-debug fix left
            # the job in 'running' forever (#247).
            cq.set_state(c, jid, state, result=result, **({"pr_url": url} if url else {}))
            if applied:
                cq.meta_set(c, "fail_streak", 0)
            c.commit()
            log("auto-debug #%s applied patch -> %s" % (jid, state))
        except Exception as e:
            result = (result or "") + "; auto-debug patch: %s: %s" % (type(e).__name__, str(e)[:200])
            log("auto-debug #%s patch did not land: %s" % (jid, type(e).__name__))
    elif diag["fix"] == "install tool":
        try:
            r = sh([str(HOME / "cios/bin/cios-toolchain"), "inventory"], timeout=120)
            result = (result or "") + "; auto-debug toolchain-missing, inventory written"
            log("auto-debug #%s toolchain inventory rc=%s" % (jid, r.returncode))
        except Exception as e:
            log("auto-debug toolchain inventory failed: " + type(e).__name__)
    elif diag["fix"] == "split job" and not (job["parent_id"] if "parent_id" in job.keys() else None):
        try:
            _split_failed_job(c, job, diag)
            result = (result or "") + "; auto-debug split into smaller S jobs"
            state = "split"
            log("auto-debug #%s split" % jid)
        except Exception as e:
            log("auto-debug split failed: " + type(e).__name__)
    elif diag["fix"] == "smaller context":
        result = (result or "") + "; auto-debug: retry with smaller context"
    if not applied and n >= autodebug.MAX_DEBUG:
        cq.set_state(c, jid, "needs-review", result="needs-review after 3 debug tries: " + (result or "")[:400])
        c.commit()
        return "needs-review", url, "needs-review after 3 debug tries: " + (result or "")[:400]
    return state, url, result


WHOLE_FILE_HINT = (" Copy context lines exactly from the source shown (it is the current file on origin/main)."
                   " If the target file is new or under 400 lines you may instead reply with its complete"
                   " new content in one fenced code block.")


INFRA_FAIL = re.compile(r"all backends failed|remotes at cap|HTTP 4(03|13|29)|HTTP 50[234]|429 backoff|"
                        r"timed out|timeout|chain time budget|daily cap|backing off|benched", re.I)


def run_one(c, jid):
    """Run a single job in its own run dir. Returns state."""
    global RUN
    RUN = RUNS / f"{STAMP}-q{jid}"
    RUN.mkdir(parents=True, exist_ok=True)
    job = cq.get(c, jid)
    if job["kind"] == "doc" and open_reviews(c) >= 3:
        log("3 PRs already wait for review; not drafting more docs this cycle")
        return "skipped-reviews"
    if mem_available_mb() < 450:
        log(f"only {mem_available_mb()} MB RAM available; deferring")
        return "skipped-ram"
    try:
        spec0 = json.loads(job["spec"] or "{}")
    except Exception:
        spec0 = {}
    spec1, lang = normalize_target(spec0)
    if spec1 != spec0:
        c.execute("UPDATE jobs SET spec=? WHERE id=?", (json.dumps(spec1), jid)); c.commit()
        log(f"#{jid} target normalized to {spec1.get('target')} ({lang})")
        job = cq.get(c, jid)
    branch = f"ec2/q-{jid}-{job['slug']}"[:80]
    cq.set_state(c, jid, "running", branch=branch, log_dir=str(RUN), attempts=job["attempts"] + 1); c.commit()
    job = cq.get(c, jid)
    log(f"running #{jid} [{job['size']}/{job['min_model']}/{job['kind']}] {job['title']}")
    state, url, result = "failed", None, ""
    try:
        git("fetch", "--depth", "20", "origin", "main", timeout=300)
        git("checkout", "-q", "-f", "-B", "main", "origin/main"); git("clean", "-fdq")
        git("checkout", "-q", "-B", branch)
        ctx = gather(job, TIER); (RUN / "context.txt").write_text(ctx)
        spec = json.loads(job["spec"])
        write_meta({"phase": "gen", "tier": TIER, "kind": job["kind"], "title": job["title"], "target": spec.get("target", ""),
                    "detail": (spec.get("detail", "") + " " + spec.get("parent_goal", "") + WHOLE_FILE_HINT).strip(), "ctx_path": RUN / "context.txt",
                    "prompt_path": RUN / "prompt.txt", "out_path": RUN / "model-reply.txt"})
        spec_i = spec if isinstance(spec, dict) else {}
        if job["kind"] == "toolchain" and spec_i.get("action") == "install":
            log("toolchain install #%s" % jid)
            cmd = [str(HOME / "cios/bin/cios-toolchain"), "install"]
            if spec_i.get("dnf"):
                cmd += ["--dnf", *list(spec_i["dnf"])]
            if spec_i.get("pip"):
                cmd += ["--pip", *list(spec_i["pip"])]
            if spec_i.get("venv"):
                cmd += ["--venv", str(spec_i["venv"])]
            if spec_i.get("github"):
                cmd += ["--github", *list(spec_i["github"])]
            r = sh(["nice", "-n", "15", *cmd], timeout=900)
            (RUN / "toolchain-install.log").write_text((r.stdout or "") + "\n" + (r.stderr or ""))
            if r.returncode == 0:
                state, result = "done", "toolchain install ok: " + (r.stdout or "")[-300:].replace("\n", " ")
            else:
                state, result = "failed", "toolchain install failed: " + (r.stderr or r.stdout or "")[-300:].replace("\n", " ")
            raise _ToolchainDone(state, result)
        chain = routing.chain_for_job(job, sh, "run")
        if not routing.is_easy_job(job) and not chain:
            raise RuntimeError("remotes at cap; deferring mid/hard job")
        log("route %s chain=%s" % ("easy/local-first" if routing.is_easy_job(job) else "quota-ranked", chain or "none"))
        t0 = time.time(); skynet(chain=chain)
        used_b = ""
        try:
            used_b = (json.loads((HOME / "cios/state/model-last.json").read_text()) or {}).get("backend") or ""
        except Exception:
            used_b = ""
        log(f"model replied in {time.time() - t0:.0f}s" + (f" via {used_b}" if used_b else ""))
        reply = (RUN / "model-reply.txt").read_text()
        if reply.startswith("ERROR "):
            raise RuntimeError("model backend: " + reply[:300])
        import hashlib
        rh = hashlib.sha256(reply.encode()).hexdigest()
        if cq.meta_get(c, f"reply:{jid}") == rh:
            c.execute("UPDATE jobs SET attempts=? WHERE id=?", (int(W["max_attempts"]), jid)); job = cq.get(c, jid)
            raise Junk("model returned the identical answer as last time")
        cq.meta_set(c, f"reply:{jid}", rh); c.commit()
        files, summary = HANDLERS.get(job["kind"], h_patch)(job, reply)
        lines = guards(files)
        ok, gate = host_gate()
        if not ok:
            raise Junk("host gate failed: " + "; ".join(l for l in gate if "rc=0" not in l)[:400])
        git("-c", "user.name=CIOS CENTCOMM (EC2)", "-c", "user.email=ariel3samael57-sonofjerry@users.noreply.github.com",
            "commit", "-q", "-m", f"{job['title']}\n\nCIOS dev queue job #{jid} ({TIER} model via Skynet cios_dev.sky). {summary}.")
        state, url, result = pr_and_merge(c, job, branch, f"{summary} ({lines} diff lines)", gate)
    except _ToolchainDone as e:
        state, result = e.state, e.result
    except Junk as e:
        result = f"unusable model output: {e}"
        used_b = ""
        try:
            used_b = (json.loads((HOME / "cios/state/model-last.json").read_text()) or {}).get("backend") or ""
        except Exception:
            used_b = ""
        if routing.is_easy_job(job) and used_b == "local" and routing.remotes_have_quota(sh):
            ranked = routing.quota_remote_chain(sh)
            log("local checks failed; escalating #%s to remotes %s" % (jid, ranked))
            try:
                git("checkout", "-q", "-f", "main", check=False); git("clean", "-fdq", check=False)
                git("checkout", "-q", "-B", branch)
                t1 = time.time(); skynet(chain=ranked)
                log("escalate replied in %.0fs" % (time.time() - t1))
                reply2 = (RUN / "model-reply.txt").read_text()
                if reply2.startswith("ERROR "):
                    raise RuntimeError("model backend: " + reply2[:300])
                files, summary = HANDLERS.get(job["kind"], h_patch)(job, reply2)
                lines = guards(files)
                ok, gate = host_gate()
                if not ok:
                    raise Junk("host gate failed: " + "; ".join(l for l in gate if "rc=0" not in l)[:400])
                git("-c", "user.name=CIOS CENTCOMM (EC2)", "-c", "user.email=ariel3samael57-sonofjerry@users.noreply.github.com",
                    "commit", "-q", "-m", job["title"] + "\n\nCIOS dev queue job #%s (escalated from local). %s." % (jid, summary))
                state, url, result = pr_and_merge(c, job, branch, "%s (%s diff lines)" % (summary, lines), gate)
            except Exception as e2:
                result = "unusable model output: %s; escalate: %s: %s" % (e, type(e2).__name__, str(e2)[:300])
                state = "pending"
        elif job["attempts"] >= int(W["max_attempts"]):
            nxt_tier = {"tiny": "mid", "mid": "large"}.get(job["min_model"])
            if nxt_tier:
                c.execute("UPDATE jobs SET min_model=? WHERE id=?", (nxt_tier, jid))
                state = "blocked-needs-bigger-model"; result += f"; {job['attempts']} tries at {TIER}, S piece cannot be split further -> needs {nxt_tier}"
            else:
                state = "pending"
        else:
            state = "pending"
    except Exception as e:
        result = f"error: {type(e).__name__}: {str(e)[:500]}"; state = "failed"
    finally:
        git("checkout", "-q", "-f", "main", check=False); git("clean", "-fdq", check=False)
    if state in ("pending", "failed"):
        if state == "failed" and chores.rate_limit_only(result or ""):
            state = "pending"
        delay = min(int(W["backoff_base_min"]) * 2 ** (job["attempts"] - 1), int(W["backoff_cap_min"])) * 60
        if chores.rate_limit_only(result or ""):
            delay = min(delay, 20 * 60)
        cq.set_state(c, jid, state, result=result, next_try_at=time.time() + delay)
        # Provider limits/timeouts are not job failures; they must not trip the
        # global backoff while other backends still have quota (fix 2026-11-17).
        infra = bool(INFRA_FAIL.search(result or ""))
        streak = int(cq.meta_get(c, "fail_streak", "0")) + (state == "failed" and not infra); cq.meta_set(c, "fail_streak", streak)
        if state == "failed" and streak >= 3:
            cq.meta_set(c, "next_cycle_at", time.time() + min(2 ** (streak - 2), 24) * 3600)
        result += " (retry not before %s)" % time.strftime("%m-%d %H:%M %Z", time.localtime(time.time() + delay))
    else:
        cq.set_state(c, jid, state, result=result, **({"pr_url": url} if url else {}))
        if state in ("done", "review"):
            cq.meta_set(c, "fail_streak", 0)
    if state != "done" and url is None:
        git("push", "origin", "--delete", branch, check=False)
        git("branch", "-D", branch, check=False)
    cq.rollup(c)
    cq.meta_set(c, "last_cycle", f"{STAMP} #{jid} -> {state}"); c.commit()
    if state in ("pending", "failed") and result:
        state, url, result = maybe_autodebug(c, job, state, url, result)
    log("#{0} -> {1}: {2}".format(jid, state, re.sub(r"\s+", " ", result).strip()))
    try:
        routing.record_job_outcome(job, state, 0, "", result, is_kraken=is_kraken_job(job))
    except Exception:
        pass

    note = (f"# CIOS dev queue cycle {STAMP}\n\n- Job: #{jid} {job['title']} ({job['size']}, {job['kind']}, milestone {job['milestone']})\n"
            f"- Model tier: {TIER}\n- Result: **{state}** - {result}\n- PR: {url or 'none'}\n\n## Log\n```\n" + "\n".join(LOG_LINES) + "\n```\n")
    drive_note(note, f"{STAMP}-q{jid}-{state}.md")
    (RUN / "cycle.log").write_text("\n".join(LOG_LINES) + "\n")
    return state


def dry_run(c):
    """Select the next job exactly like a real cycle, but run nothing.
    No Skynet, no model call, no git, no GitHub, no DB writes."""
    ranked = routing.quota_remote_chain(sh)
    tier = TIER if ranked else "tiny"
    dbg = [j for j in autodebug.next_debug_jobs(c) if (routing.is_easy_job(j) or ranked)]
    scores = scheduler.load_scores()
    def _g(j):
        return {"kind": j["kind"], "size": j["size"], "milestone": j["milestone"], "id": j["id"], "title": j["title"]}
    if dbg:
        pick, why = scheduler.pick(dbg, scores, _g)
        log("dry-run: would debug #%s (%s) chain=%s" % (pick["id"], why, ranked or "local"))
        return 0
    ready = ready_jobs(c, tier)
    for j in ready[:50]:
        normalize_target(json.loads(j["spec"] or "{}"))
    pick, why = scheduler.pick(ready, scores, _g) if ready else (None, "empty")
    log("dry-run: %d ready, would run #%s (%s) chain=%s" % (len(ready), pick["id"] if pick else "none", why, ranked or "local"))
    return 0


def main():
    global TIER
    RUN.mkdir(parents=True, exist_ok=True)
    c = cq.db()
    if cq.meta_get(c, "paused", "0") == "1":
        log("queue paused (cq resume to restart)"); return 0
    nxt = float(cq.meta_get(c, "next_cycle_at", "0"))
    if time.time() < nxt and "--force" not in sys.argv:
        log("in global backoff until " + time.strftime("%H:%M %Z", time.localtime(nxt))); return 0
    free_gb = shutil.disk_usage("/").free / 2**30
    used_mb = int(sh(["du", "-sm", str(Q)]).stdout.split()[0])
    if free_gb < float(W["min_free_gb"]) or used_mb > int(W["queue_disk_budget_mb"]):
        log(f"disk guard: {free_gb:.1f} GB free, queue uses {used_mb} MB; skipping"); return 0
    TIER = sh([str(MODEL), "--tier"]).stdout.strip() or "tiny"
    n = cq.unblock_for_tier(c, TIER); c.commit()
    chain = (CFG["model"].get("backend_chain") or "gemini, groq, openrouter, local").strip()
    used = sh([str(MODEL), "--backend"]).stdout.strip()
    log(f"cycle {STAMP} tier={TIER} backend={used} chain={chain} unblocked={n} free={free_gb:.1f}GB queue={used_mb}MB")
    ok_g, gmsg = load_guard_ok()
    log(gmsg)
    if not ok_g:
        cq.meta_set(c, "last_cycle", f"{STAMP} skipped load-guard"); c.commit()
        return 0

    if "--dry-run" in sys.argv:
        return dry_run(c)
    sync_reviews(c)
    # A job left 'running' by a crash or an unpersisted state is reset (2 h).
    for r in c.execute("SELECT id, pr_number FROM jobs WHERE state='running' AND updated_at < ?", (time.time() - 7200,)).fetchall():
        nxt = "review" if r["pr_number"] else "pending"  # review -> sync_reviews reads the PR
        cq.set_state(c, r["id"], nxt, result="reset: was stuck in running")
        log(f"#{r['id']} was stuck in running; reset to {nxt}")
    c.commit()
    force_job = None
    if "--job" in sys.argv:
        force_job = int(sys.argv[sys.argv.index("--job") + 1])
    # Log today's backend counts so we can see whether Groq/remotes are used.
    log(usage_summary())
    cycle_t0 = time.time()
    budget = 25 * 60
    ran = 0
    outcomes = []
    chores_ran = 0
    fill_proc = None
    try:
        chores_ran += int(bool(chores.requeue_rate_limit_jobs(c, cq, log)))
    except Exception:
        pass
    cap0 = load_capacity(parallel=True)
    if cap0.get("allow_parallel") and force_job is None:
        try:
            fill_proc = subprocess.Popen(
                ["nice", "-n", "15", "python3", "-m", "compileall", "-q",
                 str(HOME / "cios/bin"), str(HOME / "cios/queue")],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            log("chore: compileall started in parallel (cpu fill, target 25-45%)")
        except Exception:
            fill_proc = None
    while ran < (1 if force_job is not None else 3):
        if ran > 0:
            elapsed = time.time() - cycle_t0
            if elapsed > budget - 300:
                log("cycle time budget reached after %d job(s) (%.0fs); stopping" % (ran, elapsed))
                break
            if not caps_ok():
                log("daily caps reached or no backend available after %d job(s); trying chores" % ran)
                try:
                    chores.run_chore(chores.pick_chore(), log, c, cq)
                    chores_ran += 1
                except Exception:
                    pass
                break
            free_gb = shutil.disk_usage("/").free / 2**30
            used_mb = int(sh(["du", "-sm", str(Q)]).stdout.split()[0])
            if free_gb < float(W["min_free_gb"]) or used_mb > int(W["queue_disk_budget_mb"]):
                log("disk guard after %d job(s); stopping" % ran)
                break
            if mem_available_mb() < 450:
                log("RAM low after %d job(s); stopping" % ran)
                break
        if force_job is not None:
            jid = force_job
            if cq.get(c, jid) is None:
                log(f"no such job #{jid}"); return 1
            if ran == 0:
                log(f"forced job #{jid}")
        else:
            ranked = routing.quota_remote_chain(sh)
            if ranked:
                log("quota chain this job: " + ranked)
                TIER = sh([str(MODEL), "--tier"]).stdout.strip() or TIER
            else:
                TIER = "tiny"
                log("all remotes at cap; continuing with easy local jobs only")
            dbg = [j for j in autodebug.next_debug_jobs(c) if (routing.is_easy_job(j) or ranked)]
            if dbg:
                scores = scheduler.load_scores()
                def _g(j):
                    return {"kind": j["kind"], "size": j["size"], "milestone": j["milestone"], "id": j["id"], "title": j["title"]}
                pick, why = scheduler.pick(dbg, scores, _g)
                jid = pick["id"] if pick else dbg[0]["id"]
                log("debug queue first: #%s (%s, %s)" % (jid, "easy" if routing.is_easy_job(pick or dbg[0]) else "hard", why))
            else:
                remotes_ok, avail = routing.available_tier(sh, remote_tier=TIER)
                if not remotes_ok:
                    TIER = "tiny"
                jid = plan(c, TIER)
                jid = alternate_jid(c, jid, TIER)
                if jid:
                    jobp = cq.get(c, jid)
                    side = ready_jobs(c, TIER)
                    side = chores.rank_ready(side, remotes_ok, TIER)
                    if jobp and not chores.job_fits_available(jobp, remotes_ok, TIER):
                        jid = side[0]["id"] if side else None
                        if jid:
                            log("skipped #%s (needs %s; available %s); picked #%s" % (
                                jobp["id"], jobp["min_model"], TIER, jid))
                            jobp = cq.get(c, jid)
                    if jobp and is_kraken_job(jobp):
                        side = [j for j in side if is_kraken_job(j)]
                    else:
                        side = [j for j in side if not is_kraken_job(j)]
                    if jid and len(side) > 1:
                        scores = scheduler.load_scores()
                        def _g(j):
                            return {"kind": j["kind"], "size": j["size"], "milestone": j["milestone"], "id": j["id"], "title": j["title"]}
                        pick, why = scheduler.pick(side, scores, _g)
                        if pick and pick["id"] != jid:
                            log("scheduler %s: #%s over planned #%s" % (why, pick["id"], jid))
                            jid = pick["id"]
        ok_g, gmsg = load_guard_ok()
        if not ok_g:
            log(gmsg)
            break
        if jid is None:
            cap = load_capacity(parallel=False)
            if cap.get("ok"):
                name = chores.pick_chore()
                log("no job for tier %s; running chore %s" % (TIER, name))
                try:
                    chores.run_chore(name, log, c, cq)
                    chores_ran += 1
                    outcomes.append("chore:%s" % name)
                except Exception as e:
                    log("chore %s failed: %s" % (name, type(e).__name__))
                if ran == 0 and chores_ran:
                    cq.meta_set(c, "last_cycle", f"{STAMP} chores"); c.commit()
                # One chore fills the slot if no LLM job was possible; then stop.
            elif ran == 0:
                log("nothing to run for this tier"); cq.meta_set(c, "last_cycle", f"{STAMP} idle"); c.commit()
            else:
                log("no further job for this tier after %d job(s)" % ran)
            break
        st = run_one(c, jid)
        job = cq.get(c, jid)
        cq.meta_set(c, "last_run_kind", "kraken" if is_kraken_job(job) else "other"); c.commit()
        outcomes.append(f"#{jid}->{st}")
        ran += 1
        if st in ("skipped-reviews", "skipped-ram"):
            break
        # A 3-failure streak sets next_cycle_at; do not start another job this cycle.
        if float(cq.meta_get(c, "next_cycle_at", "0") or 0) > time.time():
            log("global backoff set; stopping after %d job(s)" % ran)
            break
    if fill_proc is not None:
        try:
            fill_proc.wait(timeout=60)
            log("chore: parallel compileall rc=%s" % fill_proc.returncode)
        except Exception:
            try:
                fill_proc.kill()
            except Exception:
                pass
    # If CPU is still below the low watermark, run one more cheap chore.
    cap_end = load_capacity(parallel=True)
    if cap_end.get("allow_parallel") and force_job is None:
        try:
            name = chores.pick_chore("docs-index")
            chores.run_chore(name, log, c, cq)
            chores_ran += 1
            outcomes.append("chore:%s" % name)
        except Exception:
            pass
    if ran or chores_ran:
        cq.meta_set(c, "last_cycle", f"{STAMP} " + ", ".join(outcomes)); c.commit()
        log("cycle finished %d job(s) %d chore(s) in %.0fs: %s" % (ran, chores_ran, time.time() - cycle_t0, ", ".join(outcomes)))
    return 0



if __name__ == "__main__":
    sys.exit(main())
