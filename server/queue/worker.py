#!/usr/bin/env python3
"""One CIOS dev-queue cycle. Called by ~/cios/bin/cios-dev-cycle.sh under flock.

Skynet (~/cios/skynet/jobs/cios_dev.sky) decomposes, selects and prompts the
model. This file does the parts Skynet cannot: SQLite, context gathering,
validation, git, host build/test, GitHub PR/CI/merge, and the Drive note.
Never prints the GitHub token or the xAI key.
"""
import configparser, json, os, re, shutil, subprocess, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cq
import autodebug
import diagnose
import scheduler
import routing
import repos_needed
import chores
import pr_hold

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
STAMP = time.strftime("%Y-%m-%dT%H%M%S-ET") + "-p%d" % os.getpid()
RUN = RUNS / STAMP
LOG_LINES = []


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S %Z ") + msg
    LOG_LINES.append(line); print(line, flush=True)


def used_backend(job, home=None, now_ts=None):
    """Per-job backend attribution (#17299, 2026-12-26): read this job's
    model-last-job-<id>.json (written by cios-model via
    CIOS_MODEL_LAST_FILE, set by routing.chain_for_job) instead of the
    global model-last.json, which races under parallel lanes and
    mis-credits author_backend. Global only as fallback when fresh
    (ts_epoch within 1800s), matching routing.record_job_outcome."""
    base = Path(home) if home is not None else HOME
    try:
        jid = int(job.get("id") if isinstance(job, dict) else job["id"])
    except Exception:
        jid = None
    if jid is not None:
        try:
            b = (json.loads((base / "cios/state"
                             / f"model-last-job-{jid}.json").read_text())
                 or {}).get("backend") or ""
            if b:
                return b
        except Exception:
            pass
    try:
        rec = json.loads((base / "cios/state/model-last.json").read_text()) or {}
        t = time.time() if now_ts is None else now_ts
        if t - float(rec.get("ts_epoch") or 0) <= 1800:
            return rec.get("backend") or ""
    except Exception:
        pass
    return ""


def record_author_backend(c, job, backend):
    """Stamp spec.author_backend from per-job attribution (#17299).
    Never blocks the landing. Returns True when the spec changed."""
    if not backend:
        return False
    try:
        _sp = json.loads(job.get("spec") or "{}")
        if isinstance(_sp, dict) and _sp.get("author_backend") != backend:
            _sp["author_backend"] = backend
            job["spec"] = json.dumps(_sp)
            c.execute("UPDATE jobs SET spec=? WHERE id=?",
                      (job["spec"], job["id"])); c.commit()
            return True
    except Exception:
        pass  # author recording must never block the landing
    return False


def sh(cmd, cwd=None, timeout=1800, env=None, check=False):
    r = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=timeout, env=env)
    if check and r.returncode:
        raise RuntimeError(f"{cmd[:3]} rc={r.returncode}: {(r.stdout + r.stderr)[-800:]}")
    return r


def git(*a, check=True, timeout=600):
    if not Path(WORK).is_dir():
        raise RuntimeError(
            f"['git', '-C', {str(WORK)!r}] rc=128: workdir missing: {WORK}"
        )
    return sh(["git", "-C", str(WORK), *a], check=check, timeout=timeout)


def read_model_reply():
    """Read the model output, or raise if Skynet/backends wrote no file."""
    path = RUN / "model-reply.txt"
    if not path.is_file():
        raise RuntimeError(f"model produced no reply file: {path}")
    return path.read_text()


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
    if kind == "test_vectors" and spec.get("source") and spec.get("function"):
        # Source/function spec (e.g. ip_checksum): extract the C function.
        src_path = WORK / spec["source"]
        if src_path.is_file():
            src = src_path.read_text()
            fn = extract_c_function(src, spec["function"])
            if not fn:
                raise RuntimeError(f"function {spec['function']} not found in {spec['source']}")
            return fn[:limit]
        # Missing source file: fall through to the generic target/context
        # gather below, which reports a missing target instead of crashing.
    # Target/unit specs (no source/function) fall through to the generic
    # target/context gather below as well.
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
    """Write per-run meta and keep a backward-compatible current.meta copy.

    Concurrent workers must read the per-run file (via CIOS_DEV_META), not the
    shared current.meta pointer, which races when 7 workers run at once.
    """
    text = "".join(f"{k}={str(v).replace(chr(10), ' ').replace(chr(13), ' ')}\n" for k, v in d.items())
    meta_path = RUN / f"meta-{d['phase']}.txt"
    RUN.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(text)
    try:
        (RUNS / "current.meta").write_text(text)
    except Exception:
        pass
    return meta_path


# Local hybrid routing (2026-11-29): code/test jobs use the Qwen2.5-Coder-7B
# (fetched on demand from Hugging Face — the only local model that lands a full diff);
# doc jobs keep the Qwen2.5-Coder-3B default in llm. The 7B file lives on
# Hugging Face (Qwen/Qwen2.5-Coder-7B-Instruct-GGUF) and is cached permanently on disk (Adam's decision 2026-11-29).
CODE_KINDS = {"code", "test", "smart-contract", "header", "build", "port", "toolchain", "ops"}
MODEL_7B = HOME / "cios/models/qwen2.5-coder-7b-instruct-q4_k_m.gguf"
MODEL_3B = HOME / "cios/models/qwen2.5-coder-3b-instruct-q4_k_m.gguf"


def local_model_for_job(kind):
    """7B model path for diff-producing kinds, else None (llm keeps its 3B default)."""
    return str(MODEL_7B) if (kind or "") in CODE_KINDS else None


def ensure_local_model(job):
    """Fetch the 7B from Hugging Face for code/test jobs (no-op for doc jobs and when
    the file is already on disk with the right sha256). Runs before generation
    so the download is not eaten by cios-model's 300s local timeout."""
    if local_model_for_job(job["kind"]):
        r = sh([str(HOME / "cios/bin/fetch-model"), "qwen2.5-coder-7b-instruct-q4_k_m.gguf"], timeout=1800)
        if r.returncode:
            raise RuntimeError("fetch-model failed: " + (r.stdout + r.stderr)[-300:])


def skynet(timeout=1500, chain=None, meta_path=None, kind=None):
    env = dict(os.environ, SKYNET_FS_WRITE_ROOT=str(RUNS), SKYNET_LLM_BIN=str(MODEL),
               SKYNET_LLM_TIMEOUT=str(int(CFG["model"].get("timeout_sec", "600")) + 60))
    if chain:
        env["CIOS_BACKEND_CHAIN"] = chain
    # Always pin the local model explicitly: the mesh coordinator exports
    # CIOS_LLM_MODEL=SmolLM2 (a stale pre-Llama default), which would
    # otherwise win for doc jobs. Code kinds get the 7B; everything
    # else gets the 3B Coder default.
    env["CIOS_LLM_MODEL"] = local_model_for_job(kind) or str(MODEL_3B)
    if meta_path is None:
        for cand in (RUN / "meta-gen.txt", RUN / "meta-plan.txt"):
            if cand.is_file():
                meta_path = cand
                break
    if meta_path:
        env["CIOS_DEV_META"] = str(meta_path)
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
        if not pp.is_file():
            # The plan file can go missing when skynet writes nothing (or the
            # run dir is cleaned) -- a missing plan means "no plan this round",
            # not a fatal error. Return None so the caller falls back to a
            # ready job instead of crashing the mesh worker (38 crashes for
            # plan0.tsv, Nov 26-28).
            log(f"plan: {pp.name} missing after skynet; skipping plan this round")
            return None
        text = pp.read_text()
        made = cq.apply_children(c, pp)
        if made:
            log(f"Skynet decomposed parents into {made} S jobs"); c.commit(); continue
        run = None
        for line in text.splitlines():
            p = line.split("\t")
            if p[0] == "BLOCK":
                _bj = cq.get(c, int(p[1])) or {}
                try:
                    _bu = (json.loads(_bj.get("spec") or "{}") or {}).get("units") or []
                except Exception:
                    _bu = []
                if _bj.get("size") in ("M", "L", "XL") or len(_bu) >= 2:
                    log(f"BLOCK refused #{p[1]}: decomposable ({_bj.get('size')}, {len(_bu)} units) - planner must split, not block")
                elif int(_bj.get("attempts") or 0) == 0 and _bj.get("min_model") == "large":
                    c.execute("UPDATE jobs SET min_model='mid' WHERE id=?", (int(p[1]),))
                    log(f"BLOCK refused #{p[1]}: 0 attempts at large-by-guess -> demoted to mid, will try")
                else:
                    cq.set_state(c, int(p[1]), "blocked-needs-bigger-model", result=p[2] if len(p) > 2 else "", next_try_at=time.time() + 1800)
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
    spec = json.loads(job["spec"]); target = spec.get("target") or ""
    if not target.strip():
        # 2026-11-28: planner-created doc jobs ship with an empty target;
        # default to a per-job doc file instead of junking the reply.
        target = "docs/queue/" + (job.get("slug") or str(job["id"])) + ".md"
    text = reply.strip()
    # Drop opening/closing fences and typographic punctuation so a usable
    # research/doc reply is not junked for an en-dash or a leftover fence.
    text = re.sub(r"^```[^\\n]*\\n?", "", text)
    text = re.sub(r"\\n```[^\\n]*$", "", text)
    text = re.sub(r"^```.*$", "", text, flags=re.M)
    _typo = {
        "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-",
        "\u2014": "-", "\u2015": "-", "\u2212": "-",
        "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'",
        "\u201c": '"', "\u201d": '"', "\u201e": '"',
        "\u2026": "...", "\u00a0": " ", "\u2022": "-", "\u00ad": "",
    }
    for _a, _b in _typo.items():
        text = text.replace(_a, _b)
    text = text.strip()
    words = text.split()
    lines = [l for l in text.splitlines() if l.strip()]
    if not text.startswith("## "):
        m = re.search(r"^## .+", text, re.M)
        if not m:
            raise Junk("no '## ' heading")
        text = text[m.start():]
    if not 50 <= len(words) <= 450:
        raise Junk(f"{len(words)} words (want 50-450)")
    if len(set(lines)) < 0.8 * len(lines):
        raise Junk("repetitive output")
    for path in set(re.findall(r"\b((?:kernel|arch|boot|tools|tests|userland|docs)/[\w./-]+\.\w+)", text)):
        if not (WORK / path).exists():
            raise Junk(f"mentions a file that does not exist: {path}")
    if "```" in text:
        raise Junk("code fences or odd characters")
    if re.search(r"[^\x00-\x7f]", text):
        text = text.encode("ascii", "ignore").decode("ascii")
        words = text.split()
        lines = [l for l in text.splitlines() if l.strip()]
        if not text.startswith("## "):
            m = re.search(r"^## .+", text, re.M)
            if not m:
                raise Junk("no '## ' heading")
            text = text[m.start():]
            words = text.split()
            lines = [l for l in text.splitlines() if l.strip()]
        if not 50 <= len(words) <= 450:
            raise Junk("code fences or odd characters")
    rel = safe_relpath(target)
    if not rel:
        raise Junk("doc target is missing, empty, or not a safe file path")
    target = rel
    p = WORK / target
    if p.exists() and p.is_dir():
        raise Junk(f"doc target is a directory, not a file: {target}")
    p.parent.mkdir(parents=True, exist_ok=True)
    head = text.splitlines()[0].strip()
    banner = f"<!-- drafted by the CIOS dev queue (job #{job['id']}, model tier {TIER}); merged on green CI, reported -->\n"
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
    Two repairs are applied here:
    - New-file hunks (@@ -0,0 +N,M @@) whose body lines lack the '+' prefix
      (the model wrote raw file content instead of a diff) are repaired: in
      a new-file hunk every body line is an addition (the old file is
      empty), so any line that is not already '+' or a '\\' marker is
      prefixed with '+' (bare empty lines become '+' too).
    - Hunks with no '+' or '-' lines (only context) are dropped: git apply
      rejects a no-change hunk as 'corrupt patch', and a no-change hunk is
      a no-op, so dropping it cannot change what the patch does.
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
    out, i, kept_hunk = [], 0, False
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("@@"):
            # A new-file hunk has an empty old side: @@ -0,0 +N,M @@.
            is_new_file = ln.startswith("@@ -0,0 ")
            body, j = [], i + 1
            while j < len(lines):
                s = lines[j]
                if s.startswith("@@") or s.startswith("diff --git") or s.startswith("index "):
                    break
                if s.startswith("--- ") and (s.startswith("--- a/") or s.startswith("--- /dev/null")):
                    break
                if is_new_file:
                    # Every body line of a new-file hunk is an addition.
                    if s.startswith("+") or s.startswith("\\"):
                        body.append(s); j += 1; continue
                    if s.strip() == "":
                        body.append("+\n"); j += 1; continue
                    body.append("+" + s); j += 1; continue
                if s.startswith("\\"):
                    body.append(s); j += 1; continue
                if s.startswith((" ", "+", "-")):
                    body.append(s); j += 1; continue
                if s.strip() == "":
                    body.append(" \n"); j += 1; continue
                break
            old_n = sum(1 for s in body if s.startswith((" ", "-")))
            new_n = sum(1 for s in body if s.startswith((" ", "+")))
            # Drop no-change hunks: a hunk with no '+' or '-' line changes
            # nothing, and git apply rejects it as 'corrupt patch'.
            if not any(s.startswith(("+", "-")) for s in body):
                i = j
                continue
            hm = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@(.*)", ln.rstrip("\n"))
            if hm and (old_n or new_n):
                ln = "@@ -%s,%d +%s,%d @@%s\n" % (hm.group(1), old_n, hm.group(2), new_n, hm.group(3))
            out.append(ln if ln.endswith("\n") else ln + "\n")
            out.extend(body)
            kept_hunk = True
            i = j
            continue
        out.append(ln if ln.endswith("\n") else ln + "\n")
        i += 1
    if not kept_hunk:
        # Every hunk was a no-change hunk: the diff changes nothing.
        # Return None so the caller reports 'no unified diff' instead of
        # feeding git a header-only diff ('patch with only garbage').
        return None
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
    if p.exists() and p.is_dir():
        return []
    old = p.read_text(errors="replace") if p.is_file() else ""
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
            r2 = git(*apply_args, check=False)
            if r2.returncode == 0:
                return changed_files(), "patch applied (%s)" % " ".join(a for a in args[2:-1] if a.startswith("-"))
            # --check passed but the real apply failed (e.g. the patch creates
            # a file where a directory exists: --check never writes files, so
            # it cannot see the conflict). Fall through to the next strategy
            # instead of raising; the final Junk carries the real error.
            last_err = (r2.stderr or r2.stdout or "")[-300:]
            continue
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


def host_gate(job_id=None):
    """Host build/test only. Never QEMU, never boots an image."""
    logs = []; ok = True
    # --- Perfect-coding GATE 2 (Adam, Dec 8 2026): pre-PR patch diagnostics
    # with in-place correction (patch_gate.run_gate2), wired live Dec 8.
    # FAIL-CLOSED: a diagnostics error or unfixable findings block the job
    # from ready-for-pr (callers raise Junk on ok=False). Correctable
    # findings are fixed in place by patch_gate, then re-staged and
    # re-guarded here so the commit carries the corrected content and the
    # secret/size guards re-check it. Kill switch: CIOS_PATCH_GATE=off
    # (mirrors gate 1's CIOS_SPEC_GATE=off). Metrics: one line per job to
    # gate2-metrics.jsonl (written by patch_gate).
    if os.environ.get("CIOS_PATCH_GATE", "").lower() == "off":
        logs.append("gate2 SKIPPED (CIOS_PATCH_GATE=off)")
    else:
        try:
            import patch_gate
            _g2 = patch_gate.run_gate2(WORK, "origin/main", job_id=job_id)
            logs.append(patch_gate.format_report(_g2))
            if _g2.get("corrected_in_place"):
                _g2files = sorted(set(_g2.get("files") or []) |
                                  set(git("diff", "--cached", "--name-only").stdout.splitlines()))
                _g2files = [f for f in _g2files if f]
                git("add", "-A", "--", *_g2files)
                guards(_g2files)
                logs.append("gate2 fixes re-staged and re-guarded: %s" % ", ".join(_g2files))
            ok &= bool(_g2["ok"])
            if not _g2["ok"]:
                logs.append("gate2 BLOCKED ready-for-pr: unfixable findings above (fail-closed)")
        except Junk as _g2j:
            logs.append("gate2 re-guard refused corrected patch (blocked): %s" % _g2j)
            ok = False
        except Exception as _g2e:  # gate code must never crash the host gate open
            logs.append("gate2 ERROR (blocked, fail-closed): %r" % _g2e)
            ok = False
    mk = sh(["make", "-pn", "x86_64"], cwd=WORK, timeout=120).stdout
    srcs = re.search(r"^C_SRCS := (.*)$", mk, re.M).group(1).split()
    cflags = re.search(r"^CFLAGS := (.*)$", mk, re.M).group(1).replace("$(BUILD_X)", "build/x86_64").split()
    # -O0 for the gate (compile check only); drop any -O level the Makefile sets.
    cflags = ["-O0" if re.match(r"^-O[0-9s]?$", t) or t == "-Ofast" else t for t in cflags]
    if "-O0" not in cflags:
        cflags.insert(0, "-O0")
    CC = ["ccache", "cc"] if shutil.which("ccache") else ["cc"]
    def compile_one(s):
        out = "/tmp/cq-hostgate-%s.o" % re.sub(r"[^A-Za-z0-9_.-]", "_", s)
        r = sh(NICE + CC + cflags + ["-c", s, "-o", out], cwd=WORK, timeout=300)
        return (s, r.returncode, r.stderr)
    todo = [s for s in srcs if s != "kernel/evolve.c"]
    bad = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        for s, rc, err in ex.map(compile_one, todo):
            if rc:
                bad.append(s); logs.append(err[-1500:])
    logs.append(f"host freestanding compile: {len(todo) - len(bad)} ok, {len(bad)} failed {bad}")
    ok &= not bad
    tests = ["tests/ena-desc.sh", "tests/update-sig.sh"]
    if (WORK / "tests/ip-checksum.sh").exists():
        tests.append("tests/ip-checksum.sh")
    py = ["contrib/seal/tests/test_cios_journal.py", "contrib/seal/tests/test_sealc_regression.py",
          "contrib/reptilian/tests/test_cios_journal.py", "contrib/ai-lang/tests/test_cios_journal.py"]
    for t in tests:
        r = sh(NICE + ["bash", t], cwd=WORK, timeout=600)
        logs.append(f"{t}: rc={r.returncode} {(r.stdout + r.stderr).strip()[-300:]}"); ok &= r.returncode == 0
    for t in py:
        r = sh(NICE + ["python3", t], cwd=WORK, timeout=600)
        logs.append(f"{t}: rc={r.returncode}"); ok &= r.returncode == 0
    sky_py = HOME / "cios/skynet/.venv/bin/python"
    if (WORK / "lang/skynet").is_dir() and sky_py.exists():
        r = sh(NICE + [str(sky_py), "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=WORK / "lang/skynet", timeout=900)
        logs.append(f"lang/skynet pytest: rc={r.returncode} {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''}"); ok &= r.returncode == 0
    # --- STANDARDS gate (items 4/5/7): std_gate.py; a failure blocks the merge.
    # Coverage floor is enforced as a HARD BLOCK (Adam's decision 2026-11-29,
    # STANDARDS.md enforcement note): any suite below its tier floor blocks
    # the merge outright. The earlier ratchet (below-floor suites allowed
    # while not decreasing) is removed. Unmeasured suites listed in
    # coverage-exceptions.json pass with a note (explicit coordinator exception).
    try:
        import std_gate  # queue/ is already on sys.path (worker.py adds it)
        _sg_files = changed_files()  # repo-relative paths of this merge
        _sg_secrets = std_gate.scan_secrets(_sg_files)
        logs.append(_sg_secrets["report"])
        ok &= _sg_secrets["ok"]
        _sg_static = std_gate.run_static_analysis(_sg_files)
        logs.append(_sg_static["report"])
        ok &= _sg_static["ok"]
        _sg_cov = std_gate.measure_coverage(_sg_files)
        logs.append(_sg_cov["report"])
        if not _sg_cov["ok"]:
            if _sg_cov["status"] == "fail":
                # HARD BLOCK (Adam's decision 2026-11-29): a suite below its
                # tier floor blocks the merge; no ratchet grace. The
                # high-water file state/coverage-last.json is no longer
                # consulted for enforcement.
                for _sr in _sg_cov.get("suite_results", []):
                    _nm = _sr.get("suite")
                    _pc = _sr.get("coverage_pct")
                    _fl = _sr.get("floor")
                    if _nm and isinstance(_pc, (int, float)) and _fl is not None:
                        logs.append("coverage hard block: %s %.2f%% below tier floor %.0f%% (blocked, Adam's decision 2026-11-29)" % (_nm, _pc, _fl))
                ok = False
            elif _sg_cov["status"] == "unmeasured":
                _cov_exc = {}
                try:
                    _cov_exc = json.loads((Path(__file__).resolve().parent / "coverage-exceptions.json").read_text())
                except Exception:
                    _cov_exc = {}
                _unm = [_sr.get("suite") for _sr in _sg_cov.get("suite_results", []) if _sr.get("coverage_pct") is None]
                _unexc = [s for s in _unm if s not in _cov_exc]
                if _unexc:
                    logs.append("coverage: unmeasured suite(s) without exception (blocked): " + ", ".join(_unexc))
                    ok = False
                else:
                    logs.append("coverage: unmeasured suite(s) covered by recorded exception (coverage-exceptions.json); merge allowed")
            else:
                ok = False
    except Exception as _sg_e:  # gate code must never crash the host gate open
        logs.append("std_gate ERROR (merge blocked, gate must not fail open): %r" % _sg_e)
        ok = False
    sh(["rm", "-rf", str(WORK / "build")], timeout=60)
    RUN.mkdir(parents=True, exist_ok=True)  # pruned during long gate: 2026-12-28 #7499 crash
    (RUN / "host-gate.log").write_text("\n".join(logs) + "\n")
    return ok, logs


# ---------------- PR / CI / merge ----------------
def pr_and_merge(c, job, branch, summary, gate_logs):
    # STANDARDS enforcement (items 1/2/3/8): traceability, independent
    # review, defect refs. Warn-only until 2026-12-06 (STANDARDS.md
    # enforcement note 2026-11-29): real job specs today lack
    # REQ:/PARENT:/TEST: and the queue records no author per job, so a
    # hard block now would stall the queue. Failures are logged and the
    # gap is filed; after 2026-12-06 a failed check blocks the merge.
    # (Author recording + planner stamping REQ:/PARENT:/TEST: are the
    # follow-ups that close the gap; see STANDARDS.md enforcement status.)
    try:
        import std_merge
        _jobd = dict(job) if hasattr(job, "keys") else job
        # Dec 6 flip readiness (Adam backfill decision 2026-12-02):
        # stamp traceability + write the evidence review record at
        # landing if missing, and record the author backend from the
        # gate logs. Failures propagate -> fail closed below.
        import traceability_backfill as _tb
        _spec_json, _author = _tb.ensure_at_landing(_jobd, gate_logs)
        if _spec_json:
            c.execute("UPDATE jobs SET spec=? WHERE id=?", (_spec_json, _jobd.get("id")))
            _jobd["spec"] = _spec_json
        try:
            _sp2 = json.loads(_jobd.get("spec") or "{}")
            if isinstance(_sp2, dict) and _sp2.get("author_backend"):
                _author = "cios-dev-queue via %s backend" % _sp2["author_backend"]
        except Exception:
            pass
        for _k in ("author", "author_agent"):
            try:
                _a = _jobd.get(_k) or ""
            except Exception:
                _a = ""
            if _a:
                _author = _a
                break
        _merge = {"job_id": _jobd.get("id"), "author": _author,
                  "tier": std_merge.infer_tier(_jobd)}
        _checks = std_merge.pre_merge_checks(_jobd, _merge)
        if not _checks["ok"]:
            # Dec 6 flip scope (Adam 2026-12-03): Tier 3 (docs) enforces
            # after 2026-12-06; code tiers (1/2) stay warn-only until the
            # gate-honors-reject fix (#1845) lands and the flag file
            # /root/cios/state/std-gate-code-enforce.json sets
            # {"code_enforce": true}. The Dec 3 audit found the gate
            # honoring review-1 approvals over review-2 rejects, so
            # enforcing on code before that fix would merge rejected work.
            _enforce = time.strftime("%Y-%m-%d") > "2026-12-06"
            if _enforce and _merge["tier"] in (1, 2):
                try:
                    import json as _json
                    _flag = _json.loads(open("/root/cios/state/std-gate-code-enforce.json").read())
                    _enforce = bool(_flag.get("code_enforce"))
                except Exception:
                    _enforce = False
            if not _enforce:
                log("std_merge WARN-ONLY (flip scope): " + _checks["message"])
            else:
                raise RuntimeError("std_merge pre-merge checks failed: " + _checks["message"])
    except RuntimeError:
        raise
    except Exception as _sm_e:
        # std_merge must never crash the merge path open; fail closed.
        raise RuntimeError("std_merge pre-merge checks error (merge blocked): %r" % _sm_e)

    body = (f"Opened by the CIOS dev queue on the EC2 server (job #{job['id']}, milestone {job['milestone']}).\n\n"
            f"**Task:** {job['title']}\n\n**Model tier:** {TIER} via `cios-model` (fallback chain: gemini, then groq, then openrouter, then local); Skynet `cios_dev.sky` built the prompt.\n\n"
            f"**What the model contributed:** {summary}\n\n**Host gate (no QEMU, no boot):**\n```\n" + "\n".join(gate_logs[-12:]) + "\n```\n")
    def _queue_ready(reason):
        sha = (git("rev-parse", "HEAD").stdout or "").strip()
        # Persist the named branch into the durable base repo BEFORE we
        # record ready-for-pr. The per-job clone is deleted on worker exit;
        # without this, `local commit <sha>` in queue.db pointed at a
        # vanished object (132 ready-for-pr jobs on 2026-11-27).
        try:
            import job_worktree as _jw
            persisted = _jw.persist_job_refs(Path(str(WORK)))
            verify = branch if branch in (persisted or [branch]) else None
            if verify is None:
                # persist may have used a -retained- suffix on conflict
                for name in persisted or []:
                    if name == branch or name.startswith(branch + "-retained-"):
                        verify = name
                        break
            if not verify:
                verify = branch
            vr = sh(["git", "-C", str(_jw.REFERENCE), "rev-parse", "--verify", verify], timeout=30)
            if vr.returncode != 0 or not (vr.stdout or "").strip():
                raise RuntimeError(
                    f"git rev-parse --verify {verify} failed in {_jw.REFERENCE} "
                    f"after persist (sha={sha[:12]})"
                )
            got = (vr.stdout or "").strip()
            if sha and got != sha and not got.startswith(sha) and not sha.startswith(got):
                # allow only if persist stored the same object under a suffix
                raise RuntimeError(
                    f"persisted {verify} is {got[:12]}, expected {sha[:12]}"
                )
        except Exception as e:
            raise RuntimeError(
                f"failed to persist {branch} ({sha[:12]}) into the base repo "
                f"before ready-for-pr: {type(e).__name__}: {e}"
            ) from e
        pr_hold.queue_ready(
            source="worker", job_id=job["id"],
            repo=f"{GH['owner']}/{GH['repo']}",
            worktree=str(WORK), branch=branch, sha=sha,
            title=f"[queue #{job['id']}] {job['title']}",
            body=body, c=c,
        )
        log(f"queued {branch} as ready-for-pr (no push); persisted in base repo; {reason}")
        return "ready-for-pr", None, f"local commit {sha[:7]} on {branch}; {reason}"
    if pr_hold.is_held():
        return _queue_ready(pr_hold.status_line())
    # Respect the daily PR-open cap on the direct path too: queue_ready
    # defers opening to resume_batch, which enforces the cap. Without
    # this, cap-reached days turned good work into PR-create failures
    # that tripped the global fail streak (2026-12-01 stall).
    _opened = pr_hold.opened_today(c)
    _cap = pr_hold.max_per_day()
    if _opened >= _cap:
        return _queue_ready(
            f"PR-open cap reached ({_opened} today, max {_cap}); queued for resume")
    git("push", "-u", "origin", f"HEAD:refs/heads/{branch}", timeout=60)  # #17280: push timeout 60s
    code, pr = gh("POST", "/pulls", {"title": f"[queue #{job['id']}] {job['title']}", "head": branch, "base": "main", "body": body})
    if code not in (200, 201):
        # The work passed the gate and the branch push succeeded; a
        # PR-create failure is a PR-flow problem, not a job failure.
        # Queue it for resume (which retries under the cap and notes
        # failures visibly) instead of failing the job, deleting the
        # branch, and tripping the global fail streak.
        log(f"PR create failed HTTP {code}: {str(pr)[:200]}; "
            "queueing ready-for-pr for resume")
        return _queue_ready(f"PR create failed HTTP {code}; queued for resume")
    num, url, sha = pr["number"], pr["html_url"], pr["head"]["sha"]
    cq.set_state(c, job["id"], "running", pr_url=url, pr_number=num); c.commit()
    # Count direct-path opens toward the daily cap: opened_today() only
    # sees ready_for_pr rows, so an unrecorded direct open is invisible
    # to the cap (2026-12-02: PR #247; counter 73 vs 74 on GitHub).
    try:
        pr_hold.record_opened(
            source="worker-direct", branch=branch, pr_number=num,
            pr_url=url, sha=sha, title=f"[queue #{job['id']}] {job['title']}",
            job_id=job["id"], c=c,
        )
    except Exception as _ro_e:
        log(f"record_opened PR #{num} failed: {type(_ro_e).__name__}: {_ro_e}")
    log(f"PR #{num} {url}")
    def _finish(state, url, result):
        # Status-fiction fix (#17281, audit F6): the direct row must not
        # stay 'pr-opened-direct' forever. Merged -> 'merged' in the same
        # flow that returns done to the caller (which then records the
        # job done); still-open outcomes (review/failed) -> 'pr-opened',
        # the true open set. Commits immediately inside mark_pr_status
        # so no write lock is held across the caller's remaining work.
        try:
            if state == "done":
                pr_hold.mark_pr_status(num, "closed", merged=True, c=c,
                                       note=result)
            else:
                pr_hold.mark_pr_status(num, "open", merged=False, c=c,
                                       note=result)
        except Exception as _mp_e:
            log(f"mark_pr_status PR #{num} failed: "
                f"{type(_mp_e).__name__}: {_mp_e}")
        return state, url, result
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
        return _finish("review", url, ("the server's GitHub token cannot read CI results (needs Checks: read). "
                               "PR left open; nothing merged without seeing green CI"))
    if st == "pending":
        return _finish("review", url, f"CI not finished within timeout ({summary_ci}); the next cycle re-checks")
    if st == "red":
        return _finish("failed", url, f"CI not green: {summary_ci}")
    if review_only:  # off since 2026-11-23 (auto_merge_docs_min_tier = tiny): docs merge on green CI
        return _finish("review", url, f"CI green ({summary_ci}); tiny-model doc left for review")
    return _finish(*merge(num, sha, job["title"], summary_ci, url))


_LAST_CI_RUNS = {"sha": None, "runs": [], "fetched": 0}
_CI_REPO_CACHE = {"fetched": 0, "fast": 0, "sample": 0, "evidence": ""}


def _run_seconds(run):
    """Seconds between a workflow run's created_at and updated_at, or None."""
    try:
        from datetime import datetime
        a = datetime.fromisoformat((run.get("created_at") or "").replace("Z", "+00:00"))
        b = datetime.fromisoformat((run.get("updated_at") or "").replace("Z", "+00:00"))
        return (b - a).total_seconds()
    except Exception:
        return None


def ci_infra_signal(sha=None):
    """(is_infra, evidence). True when Actions is failing fast repo-wide:
    free-tier minutes exhausted or an outage. A real AIOS run takes >=60s;
    minutes-exhausted runs die in ~3-5s. A single SHA failing fast with a
    healthy repo is NOT infra (that PR probably broke the workflow), so
    repo-wide corroboration is required; only when the repo-wide check
    itself is unavailable does a lone fast failure count as infra.
    The repo-wide check is cached 10 minutes: at most one extra API call
    per cycle."""
    global _CI_REPO_CACHE
    runs = []
    if sha and _LAST_CI_RUNS.get("sha") == sha and time.time() - _LAST_CI_RUNS.get("fetched", 0) < 600:
        runs = _LAST_CI_RUNS.get("runs") or []
    elif sha:
        code, data = gh("GET", f"/actions/runs?head_sha={sha}&per_page=20")
        if code == 200:
            runs = data.get("workflow_runs") or []
    completed = [r for r in runs if (r.get("status") or "") == "completed"]
    durs = [_run_seconds(r) for r in completed]
    fast_fail = [r for r in completed if (r.get("conclusion") or "") == "failure"
                 and _run_seconds(r) is not None and _run_seconds(r) < diagnose.FAST_FAIL_SEC]
    sha_ev = ""
    if completed and all(d is not None for d in durs):
        sha_ev = "this SHA: %d run(s) took %s" % (
            len(completed), ", ".join("%.0fs" % d for d in durs))
    repo_ok = time.time() - _CI_REPO_CACHE.get("fetched", 0) <= 600
    if not repo_ok:
        code, data = gh("GET", "/actions/runs?per_page=%d" % diagnose.REPO_SAMPLE)
        if code == 200:
            rr = data.get("workflow_runs") or []
            cc = [r for r in rr if (r.get("status") or "") == "completed"]
            ff = [r for r in cc if (r.get("conclusion") or "") == "failure"
                  and _run_seconds(r) is not None and _run_seconds(r) < diagnose.FAST_FAIL_SEC]
            _CI_REPO_CACHE.update(
                fetched=time.time(), fast=len(ff), sample=len(cc),
                evidence="%d/%d recent repo runs failed in %s" % (
                    len(ff), len(cc),
                    ", ".join("%.0fs" % _run_seconds(r) for r in ff) or "?"))
            repo_ok = True
    if repo_ok and _CI_REPO_CACHE.get("fast", 0) >= diagnose.REPO_FAST_FAIL_MIN:
        return True, _CI_REPO_CACHE.get("evidence", "")
    if not repo_ok and completed and fast_fail and len(fast_fail) == len(completed):
        return True, (sha_ev + " (repo-wide check unavailable)") if sha_ev else "this SHA failed fast (repo-wide check unavailable)"
    return False, sha_ev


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
    _LAST_CI_RUNS.update(sha=sha, runs=runs, fetched=time.time())
    summ = ", ".join(f"{r.get('name')}={r.get('conclusion') or r.get('status')}" for r in runs) or "no Actions runs yet"
    if not runs or int(data.get("total_count") or 0) == 0:
        return "pending", summ
    if any((r.get("status") or "") != "completed" for r in runs):
        return "pending", summ
    ok = {"success", "skipped", "neutral"}
    # Cancelled/timed-out/stale runs are not evidence against the PR
    # (concurrency cancellations mass-failed reviews 2026-12-06):
    # HOLD as pending so sync_reviews re-probes instead of failing.
    hold = {"cancelled", "timed_out", "stale", "action_required", None}
    conclusions = [r.get("conclusion") for r in runs]
    if any(c in hold for c in conclusions) and not any(c == "failure" for c in conclusions):
        return "pending", summ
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
    # Single-flight: every lane runs this sweep each cycle. Without a
    # lock, the 2026-12-05 GitHub Actions outage produced 4 duplicate
    # state=failed events per job (45 jobs mass-failed in 64s).
    import fcntl
    lock_f = open(Q / "sync-reviews.lock", "a+")
    try:
        fcntl.flock(lock_f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        log("sync_reviews: another lane holds the sweep lock; skipping")
        lock_f.close()
        return
    try:
        _sync_reviews_locked(c)
    finally:
        fcntl.flock(lock_f, fcntl.LOCK_UN)
        lock_f.close()


def _sync_reviews_locked(c):
    if pr_hold.is_held():
        n = c.execute("SELECT COUNT(*) FROM jobs WHERE state='review' AND pr_number IS NOT NULL").fetchone()[0]
        log(f"{pr_hold.status_line()}: leaving {n} open PR(s) as-is (no merge, no close)")
        return
    # Commit after each job's set_state: holding one write transaction
    # across slow gh() calls starved every other writer past its 30s
    # busy_timeout ("database is locked", 2026-12-01).
    # Held jobs (infra-ci / first-red re-probe) carry a future
    # next_try_at; skip them until it passes so a CI outage is probed
    # at most once per hold window, not once per lane per cycle.
    for j in c.execute(
        "SELECT * FROM jobs WHERE state='review' AND pr_number IS NOT NULL "
        "AND (next_try_at IS NULL OR next_try_at <= ?)", (time.time(),)
    ).fetchall():
        code, pr = gh("GET", f"/pulls/{j['pr_number']}")
        if code != 200:
            continue
        if pr.get("merged"):
            pr_hold.mark_pr_status(j["pr_number"], "closed", merged=True, c=c,
                                   note="PR merged by a human")
            cq.set_state(c, j["id"], "done", result="PR merged by a human"); c.commit(); log(f"#{j['id']} PR merged by hand -> done")
        elif pr.get("state") == "closed":
            pr_hold.mark_pr_status(j["pr_number"], "closed", merged=False, c=c,
                                   note="PR closed without merge")
            cq.set_state(c, j["id"], "failed", result="PR closed without merge"); c.commit(); log(f"#{j['id']} PR closed -> failed")
        elif pr.get("mergeable_state") == "dirty" or pr.get("mergeable") is False:
            # Conflicted PR cannot merge until rebased/superseded.
            # Hold for 1h instead of burning CI + merge calls every
            # cycle (#463 generated 33 re-checks in 2h and helped
            # exhaust the GitHub quota on 2026-12-05).
            cq.set_state(c, j["id"], "review",
                         result="PR conflicted (mergeable_state=dirty); re-check in 1h",
                         next_try_at=time.time() + 3600)
            c.commit(); log(f"#{j['id']} PR conflicted -> held in review (re-check 1h)")
        elif j["kind"] != "doc" or cq.TIERS[TIER] >= cq.TIERS[W.get("auto_merge_docs_min_tier", "mid")]:
            st, summ = ci_status(pr["head"]["sha"])
            if st == "green":
                if int(cq.meta_get(c, f"ci_red:{j['id']}", "0") or 0):
                    cq.meta_set(c, f"ci_red:{j['id']}", 0); c.commit()
            if st == "green" and W.getboolean("auto_merge"):
                state, _, res = merge(j["pr_number"], pr["head"]["sha"], j["title"], summ, pr["html_url"])
                pr_hold.mark_pr_status(j["pr_number"], "closed" if state == "done" else "open",
                                       merged=(state == "done"), c=c, note=res)
                cq.set_state(c, j["id"], state, result=res); c.commit(); log(f"#{j['id']} re-checked: {res}")
            elif st == "red":
                is_infra, ev = ci_infra_signal(pr["head"]["sha"])
                if is_infra:
                    # CI infra outage (Actions failing fast repo-wide) is
                    # not a job failure: hold in review and re-probe after
                    # the hold window. Failing here orphaned 45 jobs on
                    # 2026-12-05 (failed jobs are never re-checked).
                    holds = int(cq.meta_get(c, f"infra_hold:{j['id']}", "0") or 0) + 1
                    cq.meta_set(c, f"infra_hold:{j['id']}", holds)
                    cq.set_state(c, j["id"], "review",
                                 result=f"CI not green: {summ} [infra-ci hold {holds}: {ev}]",
                                 next_try_at=time.time() + int(W["backoff_cap_min"]) * 60)
                    c.commit(); log(f"#{j['id']} CI red -> held in review (infra-ci hold {holds}: {ev})")
                    if holds == 3:
                        auto_report(j["id"], "review",
                                    "CI still failing fast after %d infra holds [%s]; holding in review, re-probing daily" % (holds, ev))
                else:
                    # Real red: require 2 consecutive red observations
                    # before failing, so one flaky run cannot kill a job
                    # whose PR goes green on the next probe.
                    reds = int(cq.meta_get(c, f"ci_red:{j['id']}", "0") or 0) + 1
                    cq.meta_set(c, f"ci_red:{j['id']}", reds)
                    if reds < 2:
                        cq.set_state(c, j["id"], "review",
                                     result=f"CI not green: {summ} [red {reds}/2; holding for re-probe]",
                                     next_try_at=time.time() + 1800)
                        c.commit(); log(f"#{j['id']} CI red -> held in review (red {reds}/2)")
                    else:
                        cq.meta_set(c, f"ci_red:{j['id']}", 0)
                        cq.set_state(c, j["id"], "failed", result=f"CI not green: {summ}"); c.commit(); log(f"#{j['id']} CI red -> failed")
    cq.rollup(c); c.commit()


def open_reviews(c):
    # Stale reviews only (in review >6h): fresh PRs in pacer flow must
    # not block doc drafting (439 fresh reviews froze docs 2026-12-06).
    import time as _t
    return c.execute(
        "SELECT COUNT(*) FROM jobs j WHERE j.state='review' AND "
        "(SELECT MAX(ts) FROM events e WHERE e.job_id=j.id) < ?",
        (_t.time() - 6*3600,),
    ).fetchone()[0]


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


def _wait_for_load_settle(max_wait=150, interval=15, _ok=None, _sleep=None,
                          _now=None, _rand=None):
    """Hold a claim while load settles instead of release+reclaim.

    Burn lanes claim on a load dip, then sibling worktree prep spikes
    CPU and every lane's inner guard trips together: release (90s
    backoff) -> clean -> reclaim in sync, forever (2026-12-05 herd
    churn: 133 running events / 29 jobs in 2h). Waiting in place with
    jittered re-checks lets the spike pass and desyncs the lanes.
    Returns (ok, msg, waited_sec).
    """
    import random as _random
    _ok = _ok or load_guard_ok
    _sleep = _sleep or time.sleep
    _now = _now or time.time
    _rand = _rand or _random.uniform
    start = _now()
    while True:
        ok, msg = _ok()
        waited = _now() - start
        if ok:
            return True, msg, waited
        if waited >= max_wait:
            return False, msg, waited
        _sleep(min(interval + _rand(0, 5), max_wait - waited))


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




def _priority_bypass(c) -> bool:
    """Adam 2026-12-03: priority jobs (morder<0: forex, gate fixes, rebases,
    blockers he ordered) push past the CPU/disk load guard. Memory hard
    blocks (mem/swap reasons) still stop everything."""
    try:
        cap = load_capacity(parallel=False)
        reasons = cap.get("reasons") or []
        if any(r.startswith("mem") or r.startswith("swap") for r in reasons):
            return False
        row = c.execute(
            "SELECT COUNT(*) FROM jobs WHERE state='pending' AND paused=0 AND morder<0 "
            "AND (next_try_at IS NULL OR next_try_at<=?)", (time.time(),)).fetchone()
        return bool(row and row[0] > 0)
    except Exception:
        return False


def _is_priority_job(c, jid) -> bool:
    try:
        r = c.execute("SELECT morder FROM jobs WHERE id=?", (jid,)).fetchone()
        return bool(r and (r[0] or 0) < 0)
    except Exception:
        return False

_ready_cache = {}
def ready_jobs(c, tier, skip_stuck=False):
    # Memoized 10s (2026-12-20 scan fix): runnable_for_tiers +
    # alternate_jid recomputed this full pending scan up to 9x/cycle.
    key = (tier, skip_stuck)
    hit = _ready_cache.get(key)
    if hit and time.time() - hit[0] < 10:
        return list(hit[1])
    out = _ready_jobs_uncached(c, tier, skip_stuck)
    _ready_cache[key] = (time.time(), out)
    return list(out)

_dep_state_cache = {}
def _deps_done_batched(c, row, skip_stuck):
    # One IN query for all dep states, cached 10s, instead of a
    # SELECT per dep per row (N+1, 2026-12-20 scan fix).
    try:
        deps = json.loads(row["deps"] or "[]")
    except Exception:
        return False
    if not deps:
        return True
    now_t = time.time()
    missing = [d for d in deps if d not in _dep_state_cache or now_t - _dep_state_cache[d][0] >= 10]
    if missing:
        marks = ",".join("?" * len(missing))
        found = {}
        try:
            _rows = c.execute(f"SELECT id,state,next_try_at,superseded_by FROM jobs WHERE id IN ({marks})", missing).fetchall()
        except Exception:  # pre-retire-column DB
            _rows = c.execute(f"SELECT id,state,next_try_at,NULL AS superseded_by FROM jobs WHERE id IN ({marks})", missing).fetchall()
        for r in _rows:
            found[r["id"]] = (r["state"], r["next_try_at"], r["superseded_by"])
        for d in missing:
            _dep_state_cache[d] = (now_t, found.get(d))
    for d in deps:
        st = _dep_state_cache[d][1]
        if st is None:
            return False
        state, nxt = st[0], st[1]
        if state in ("done", "ready-for-pr", "merged-unproven", "retired"):
            continue
        if state == "superseded":
            # Satisfied via keeper only (dependents normally repointed at
            # supersede time); no keeper recorded = legacy terminal row.
            _keeper = st[2] if len(st) > 2 else None
            if not _keeper:
                continue
            _k = c.execute("SELECT state FROM jobs WHERE id=?", (_keeper,)).fetchone()
            if _k and _k[0] in ("done", "ready-for-pr", "merged-unproven",
                                "retired", "superseded"):
                continue
            return False
        if skip_stuck and state in cq.STUCK_DEP_STATES:
            if nxt is not None and nxt > now_t:
                return False
            continue
        return False
    return True

def _ready_jobs_uncached(c, tier, skip_stuck=False):
    ranks = {"tiny": 0, "mid": 1, "large": 2}
    tr = ranks.get(tier or "tiny", 0)
    tnow = time.time()
    # Doc gate at selection (2026-12-05): while >=3 PRs wait in
    # review, non-priority doc jobs are not ready, so lanes claim
    # code/test work directly instead of claiming docs that run_one
    # bounces with skipped-reviews (178 bounce cycles/2h). run_one's
    # post-claim check stays as backstop for races and --job runs.
    reviews_open = open_reviews(c)
    out = []
    for row in c.execute(
        "SELECT * FROM jobs WHERE state='pending' AND paused=0 "
        "AND (next_try_at IS NULL OR next_try_at<=?) "
        "ORDER BY priority DESC, morder, COALESCE(parent_id,id), seq, id",  # C1 2026-12-26: p1 first, forex(-15) first among p1
        (tnow,),
    ):
        if cq.is_ask_ariel(row):
            continue
        if (row["kind"] or "") == "kbot-selfdev":
            continue  # run only by ~/cios/bin/krakenbot-self-dev (bot-local git, denylist, paper-only)
        if (row["kind"] or "") == "doc" and (row["morder"] or 0) >= 0 and reviews_open >= 3:
            continue  # doc gate at selection; priority docs (morder<0) exempt
        if ranks.get(row["min_model"] or "tiny", 0) > tr:
            continue
        if not _deps_done_batched(c, row, skip_stuck):
            continue
        out.append(cq.as_dict(row))
    return out


def runnable_for_tiers(c, preferred_tier, remotes_ok):
    """Jobs that can run now. If the preferred tier has none, fall through
    to any other tier that still has a runnable job (typically S jobs when
    mid/M is empty) instead of going straight to chores. If no tier has a
    runnable job, fall back to jobs blocked only by a stuck dep (failed,
    needs-review, blocked-needs-bigger-model) so the queue moves onto other
    work instead of idling. Adam's rule 2026-11-25."""
    order = []
    for t in (preferred_tier, "mid", "tiny", "large"):
        if t and t not in order:
            order.append(t)
    for t in order:
        side = chores.rank_ready(ready_jobs(c, t), remotes_ok, t)
        if side:
            return t, side
    for t in order:
        side = chores.rank_ready(ready_jobs(c, t, skip_stuck=True), remotes_ok, t)
        if side:
            log("queue stuck: no runnable job; skipping stuck dep(s), tier %s (%d ready)" % (t, len(side)))
            return t, side
    return preferred_tier or "tiny", []


def alternate_jid(c, planned, tier):
    """Pick the next job by alternating krakenbot and everything else.

    last_run_kind=kraken -> prefer a non-bot job; otherwise prefer a bot job.
    If the preferred side has no ready job, fall back to the other side (or the
    planned id). This is a 50/50 mix, not "run every bot job first".
    """
    last = cq.meta_get(c, "last_run_kind", "") or ""
    want_kraken = last != "kraken"
    jobs = ready_jobs(c, tier)
    # Priority floor beats the kraken alternation (C1 2026-12-26): a
    # ready priority/forex/security job is claimed before any 50/50 mix
    # pick, in claim order (ready_jobs is priority DESC, morder ASC).
    _pri = [j for j in jobs if (j.get("priority") or 0) > 0 or (j.get("morder") or 0) < 0]
    if _pri:
        pick = _pri[0]
        log("alternate pick: #%s (priority floor p=%s morder=%s) over planned #%s" % (
            pick["id"], pick.get("priority"), pick.get("morder"), planned))
        return pick["id"]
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
    _mm = "mid" if (job["min_model"] or "tiny") == "large" else (job["min_model"] or "tiny")
    _prev = None
    for i, suffix in enumerate(("(part A: smaller slice)", "(part B: remainder)")):
        _prev = cq.add_job(c, title=("%s %s" % (title, suffix))[:180], size="S",
                   min_model=_mm, kind=job["kind"] or "code", deps=[_prev] if _prev else [],
                   milestone=job["milestone"] or "M0", morder=job["morder"] or 0,
                   parent_id=job["id"], seq=i + 1,
                   priority=int(cq.row_get(job, "priority", 0) or 0),
                   spec={**spec, "detail": (spec.get("detail") or title) + " " + suffix + " Keep the change small.",
                         "source": "auto-debug-split"},
                   state="pending")
    cq.set_state(c, job["id"], "split", result="auto-debug split after " + (diag.get("class") or "failure"))
    c.commit()


AUTO_REQUEUES = 2
AUTO_REPORT_DIR = HOME / "cios/collab"


def auto_report(jid, state, res):
    """Report instead of waiting for a human: ~/cios/collab (synced to Drive) + cycle log."""
    try:
        AUTO_REPORT_DIR.mkdir(parents=True, exist_ok=True)
        p = AUTO_REPORT_DIR / time.strftime("grok-auto-report-%Y-%m-%d.md")
        new = not p.exists()
        with p.open("a") as fh:
            if new:
                fh.write("# Grok queue auto-report (no human gate; jobs run and report)\n\n")
            fh.write("- %s #%s -> %s: %s\n" % (time.strftime("%H:%M %Z"), jid, state, (res or "")[:300].replace("\n", " ")))
        os.chmod(p, 0o660)
    except Exception as e:
        log("auto-report write failed: " + type(e).__name__)


def auto_requeue_or_fail(c, jid, res):
    """Former needs-review human hold (removed 2026-11-23): requeue with a 24 h x n
    backoff up to AUTO_REQUEUES times, then mark failed. Always reported."""
    n = int(cq.meta_get(c, f"auto_requeue:{jid}", "0") or 0) + 1
    cq.meta_set(c, f"auto_requeue:{jid}", n)
    if n <= AUTO_REQUEUES:
        state = "pending"
        cq.set_state(c, jid, state, result="auto-requeued %d/%d (no human gate): %s" % (n, AUTO_REQUEUES, res),
                     next_try_at=time.time() + 86400 * n)
    else:
        state = "failed"
        cq.set_state(c, jid, state, result="failed after auto-debug and %d auto-requeues (reported): %s" % (n - 1, res))
    c.commit()
    auto_report(jid, state, res)
    log("#%s -> %s (auto, no human gate): %s" % (jid, state, (res or "")[:160]))
    return state


def maybe_autodebug(c, job, state, url, result, diag=None):
    """One in-cycle debug attempt. Easy failures use local first; mid/hard use quota-ranked remotes."""
    jid = job["id"]
    if chores.rate_limit_only(result or ""):
        log("auto-debug skipped: rate-limit/infra failure #%s" % jid)
        return state, url, result
    if diag is None:
        diag = diagnose.classify(result, run_dir=RUN)
    cls = diag["class"]
    if cls == "infra-ci":
        log("auto-debug skipped: infra-ci #%s (%s); holding, no debug try burned" % (jid, diag["what"]))
        return state, url, result
    budget = diagnose.DEBUG_BUDGET.get(cls, 2)
    if autodebug.debug_attempts(c, jid) >= budget:
        res = "debug budget %d exhausted [%s] %s | fix: %s | %s" % (budget, cls, diag["what"], diag["fix"], (result or "")[:200])
        return auto_requeue_or_fail(c, jid, res), url, res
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
    log("auto-debug #%s try %d/%d class=%s class-heuristic=%s chain=%s" % (
        jid, n, budget, cls, autodebug.classify_heuristic(bundle, result), chain or "none"))
    mdiag = autodebug.diagnose(bundle, chain, result=result, prompt_hint=diag.get("prompt_hint") or "")
    autodebug.record_pattern(mdiag["class"], autodebug.hint_for(mdiag["class"], mdiag["fix"]), jid)
    log("auto-debug #%s class=%s fix=%s err=%s" % (jid, mdiag["class"], mdiag["fix"], (mdiag.get("error") or "")[:120]))
    if mdiag.get("class") == "junk-patch":
        result = (result or "") + "; auto-debug: retry with smaller context and strict unified-diff-only instruction"
        if n >= budget:
            res = "debug budget exhausted [%s] %s | fix: %s | %s" % (cls, diag["what"], diag["fix"], (result or "")[:200])
            return auto_requeue_or_fail(c, jid, res), url, res
        return state, url, result
    applied = False
    if mdiag.get("patch") and mdiag["fix"] in ("regenerated patch", "CI fix PR"):
        try:
            git("checkout", "-q", "-f", "main", check=False); git("clean", "-fdq", check=False)
            branch = f"ec2/q-{jid}-{job['slug']}"[:80]
            git("checkout", "-q", "-B", branch)
            files, summary = h_patch(job, mdiag["patch"])
            lines = guards(files)
            ok, gate = host_gate(jid)
            if not ok:
                raise Junk("host gate failed: " + "; ".join(l for l in gate if "rc=0" not in l)[:400])
            git("-c", "user.name=CIOS CENTCOMM (EC2)", "-c", "user.email=ariel3samael57-sonofjerry@users.noreply.github.com",
                "commit", "-q", "-m", job["title"] + "\n\nCIOS auto-debug job #%s (%s). %s." % (jid, mdiag["class"], summary))
            state, url, result = pr_and_merge(c, job, branch, "auto-debug %s (%s diff lines)" % (mdiag["class"], lines), gate)
            applied = state in ("done", "review", "ready-for-pr")
            # Persist the outcome: before 2026-11-17 a merged auto-debug fix left
            # the job in 'running' forever (#247).
            cq.set_state(c, jid, state, result=result, **({"pr_url": url} if url else {}))
            if applied:
                cq.clear_fail_streak(c)
            c.commit()
            log("auto-debug #%s applied patch -> %s" % (jid, state))
        except Exception as e:
            result = (result or "") + "; auto-debug patch: %s: %s" % (type(e).__name__, str(e)[:200])
            log("auto-debug #%s patch did not land: %s" % (jid, type(e).__name__))
    elif mdiag["fix"] == "install tool":
        try:
            r = sh([str(HOME / "cios/bin/cios-toolchain"), "inventory"], timeout=120)
            result = (result or "") + "; auto-debug toolchain-missing, inventory written"
            log("auto-debug #%s toolchain inventory rc=%s" % (jid, r.returncode))
        except Exception as e:
            log("auto-debug toolchain inventory failed: " + type(e).__name__)
    elif mdiag["fix"] == "split job" and not (job["parent_id"] if "parent_id" in job.keys() else None):
        try:
            _split_failed_job(c, job, mdiag)
            result = (result or "") + "; auto-debug split into smaller S jobs"
            state = "split"
            log("auto-debug #%s split" % jid)
        except Exception as e:
            log("auto-debug split failed: " + type(e).__name__)
    elif mdiag["fix"] == "smaller context":
        result = (result or "") + "; auto-debug: retry with smaller context"
    if not applied and n >= budget:
        res = "debug budget exhausted [%s] %s | fix: %s | %s" % (cls, diag["what"], diag["fix"], (result or "")[:200])
        return auto_requeue_or_fail(c, jid, res), url, res
    return state, url, result


WHOLE_FILE_HINT = (" Copy context lines exactly from the source shown (it is the current file on origin/main)."
                   " If the target file is new or under 400 lines you may instead reply with its complete"
                   " new content in one fenced code block.")  # kept for apply-fallback only; not used in the default prompt

# Default generation instruction for code-like jobs (code/header/test/build/port/toolchain).
# Whole-file / fenced replies are a leading cause of "no valid patches" / "only garbage".
STRICT_DIFF_ONLY = (
    "Reply with only a unified diff in git format (--- a/path and +++ b/path) "
    "that applies with `git apply`. Copy context lines exactly from the source shown. "
    "No prose, no markdown fences, no explanations, and no whole-file rewrites."
)
_GARBAGE_RE = re.compile(
    r"no valid patches|only garbage was found|junk-patch|\bjunk:|no unified diff|reply has no unified diff",
    re.I,
)


def generation_detail(job, spec, reduced=False):
    """Build the detail string that Skynet cios_dev.sky puts in the model prompt."""
    spec = spec or {}
    detail = (str(spec.get("detail") or "") + " " + str(spec.get("parent_goal") or "")).strip()
    kind = (dict(job) if job else {}).get("kind") or ""
    if kind in ("doc", "test_vectors"):
        return detail
    if spec.get("repair_hint"):
        detail = (detail + " " + str(spec["repair_hint"])).strip()
    extra = STRICT_DIFF_ONLY
    if reduced:
        extra = "STRICT RETRY: smaller context. " + STRICT_DIFF_ONLY + " Output the diff and nothing else."
    return (detail + " " + extra).strip()


def is_patch_garbage(err):
    return bool(_GARBAGE_RE.search(str(err or "")))


def shrink_context(ctx, factor=2):
    ctx = ctx or ""
    keep = max(800, len(ctx) // max(int(factor), 2))
    return ctx if len(ctx) <= keep else ctx[:keep]


def _error_learn():
    path = HOME / "cios/bin/cios-error-learn"
    if not path.is_file():
        return None
    import importlib.machinery, importlib.util
    loader = importlib.machinery.SourceFileLoader("cios_error_learn", str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def playbook_consult(text, context="worker"):
    """Best-effort playbook consult. Never raises, never logs secrets."""
    try:
        mod = _error_learn()
        if not mod:
            return None
        sig = mod.normalize_signature(text or "")
        return mod.consult(sig, context=context)
    except Exception:
        return None


def playbook_record(text, action, success):
    try:
        mod = _error_learn()
        if not mod or not action:
            return
        sig = mod.normalize_signature(text or "")
        mod.record_outcome(sig, action, bool(success))
    except Exception:
        return


INFRA_FAIL = re.compile(r"all backends failed|remotes at cap|HTTP 4(03|13|29)|HTTP 50[234]|429 backoff|"
                        r"timed out|timeout|chain time budget|daily cap|backing off|benched", re.I)



def _cap_decision(c, job, err, result):
    """Decision rule at attempt cap (2026-12-26, never-again fixes).
    format/spec failure -> same-tier repair (max 2), never tier-escalate.
    capability + decomposable (M+, or S with >=2 units, no parent/children)
      -> split before blocking, once.
    capability otherwise -> tier bump / blocked (genuine bigger-model need).
    Returns (state, result). Watchdog counters in meta: wd_format_escalations
    must stay 0; wd_format_repairs / wd_split_before_block count rule firings."""
    jid = job["id"]
    if int(job.get("attempts") or 0) < int(W["max_attempts"]):
        return "pending", result
    cause = cq.classify_failure(err)
    if cause == "format":
        n = int(cq.meta_get(c, f"format_repair:{jid}", "0") or 0) + 1
        cq.meta_set(c, f"format_repair:{jid}", n)
        cq.meta_set(c, "wd_format_repairs", int(cq.meta_get(c, "wd_format_repairs", "0") or 0) + 1)
        if n <= 2:
            try:
                _sp = json.loads(job.get("spec") or "{}")
                if isinstance(_sp, dict):
                    _t = _sp.get("target") or "the target"
                    _sp["repair_hint"] = (
                        f"REPAIR {n}/2 (format failure, same tier): {_t} already exists - "
                        "EDIT it in place. Emit only a unified diff against its current "
                        "content with exact context lines; do not create a new file, do "
                        "not replace the whole file, do not re-add existing sections.")
                    _sp["edit_existing"] = True
                    c.execute("UPDATE jobs SET spec=? WHERE id=?", (json.dumps(_sp), jid))
            except Exception:
                pass
            return "pending", result + f"; format failure -> same-tier repair {n}/2, no tier escalation"
        # repair budget exhausted: decompose if possible, else fail (not block)
        if not job.get("parent_id") and not cq.children(c, jid) and not cq.meta_get(c, f"split_before_block:{jid}"):
            cq.meta_set(c, f"split_before_block:{jid}", 1)
            cq.meta_set(c, "wd_split_before_block", int(cq.meta_get(c, "wd_split_before_block", "0") or 0) + 1)
            _split_failed_job(c, job, {"class": "format-repair-exhausted"})
            return "split", result + "; format repairs exhausted -> decomposed at same tier, not blocked"
        return "failed", result + "; format repairs exhausted -> failed/needs-decomposition, not bigger-model"
    # capability
    try:
        _units = (json.loads(job.get("spec") or "{}") or {}).get("units") or []
    except Exception:
        _units = []
    decomposable = (job.get("size") in ("M", "L", "XL") or len(_units) >= 2)
    if decomposable and not job.get("parent_id") and not cq.children(c, jid) \
            and not cq.meta_get(c, f"split_before_block:{jid}"):
        cq.meta_set(c, f"split_before_block:{jid}", 1)
        cq.meta_set(c, "wd_split_before_block", int(cq.meta_get(c, "wd_split_before_block", "0") or 0) + 1)
        _split_failed_job(c, job, {"class": "capability-cap"})
        return "split", result + f"; {job['attempts']} tries at {TIER} -> decomposed before blocking"
    nxt_tier = {"tiny": "mid", "mid": "large"}.get(job["min_model"])
    if nxt_tier:
        c.execute("UPDATE jobs SET min_model=?, attempts=0 WHERE id=?", (nxt_tier, jid))
        return "blocked-needs-bigger-model", result + f"; {job['attempts']} tries at {TIER}, capability failure -> needs {nxt_tier}"
    return "blocked-needs-bigger-model", result + f"; {job['attempts']} tries at {TIER}, already at large -> needs bigger model / Muse backend"

def run_one(c, jid):
    """Run a single job in its own run dir. Returns state."""
    global RUN
    RUN = RUNS / f"{STAMP}-q{jid}"
    RUN.mkdir(parents=True, exist_ok=True)
    job = cq.get(c, jid)

    try:
        import policy_guard
        _why = policy_guard.refuse_job(job)
        if _why:
            log(f"policy refuse #{jid}: {_why}")
            cq.event(c, jid, "policy-refuse: " + _why)
            # Release the wrapper claim with a long backoff: a refused job
            # left in 'running' strands until the 2h reset, then loops.
            cq.release_claim(c, jid, 3600, "released: policy refuse (1h backoff): " + _why)
            c.commit()
            return "skipped-policy"
    except Exception as _pe:
        log("policy_guard: %s" % type(_pe).__name__)
    if job["kind"] == "doc" and open_reviews(c) >= 25 and (job["morder"] or 0) >= 0:
        # Priority jobs (morder<0, Adam 2026-12-03) are exempt: the gate
        # deadlocked when conflicted review PRs blocked the very rebase
        # and forex jobs needed to clear them.
        log("3 PRs already wait for review; not drafting more docs this cycle")
        cq.release_claim(c, jid, 300, "released: doc gate, 3 PRs in review (5m backoff)")
        c.commit()
        return "skipped-reviews"
    if mem_available_mb() < 450:
        log(f"only {mem_available_mb()} MB RAM available; deferring")
        cq.release_claim(c, jid, 120, "released: low RAM (2m backoff)")
        c.commit()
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
    # Atomic claim guard (three-worker plan 2026-11-30): a full-cycle pick is
    # only a SELECT, so re-check the state here in ONE conditional UPDATE.
    # A --job worker was claimed atomically by its wrapper just before
    # launch, so it may start from 'pending' or 'running'. Anything else
    # means another worker already owns this job (or it finished): skip
    # instead of duplicating the work.
    _allowed = ("pending", "running") if "--job" in sys.argv else ("pending",)
    _cur = c.execute(
        "UPDATE jobs SET state='running', updated_at=?, branch=?, log_dir=?, attempts=? "
        "WHERE id=? AND state IN (%s)" % ",".join("?" * len(_allowed)),
        (time.time(), branch, str(RUN), job["attempts"] + 1, jid, *_allowed))
    if _cur.rowcount != 1:
        c.rollback()
        log(f"#{jid} already claimed/finished (state={job['state']}); skipping duplicate run")
        return "skipped-claimed"
    c.execute("INSERT INTO events(job_id,ts,msg) VALUES(?,?,?)",
              (jid, time.time(), "state=running claimed-by=worker-run-one"))
    c.commit()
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
                    "detail": generation_detail(job, spec), "ctx_path": RUN / "context.txt",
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
        ensure_local_model(job)
        t0 = time.time(); skynet(chain=chain, kind=job["kind"])
        used_b = used_backend(job)  # per-job, #17299
        log(f"model replied in {time.time() - t0:.0f}s" + (f" via {used_b}" if used_b else ""))
        reply = read_model_reply()
        if reply.startswith("ERROR "):
            raise RuntimeError("model backend: " + reply[:300])
        import hashlib
        rh = hashlib.sha256(reply.encode()).hexdigest()
        if cq.meta_get(c, f"reply:{jid}") == rh:
            c.execute("UPDATE jobs SET attempts=? WHERE id=?", (int(W["max_attempts"]), jid)); job = cq.get(c, jid)
            raise Junk("model returned the identical answer as last time")
        cq.meta_set(c, f"reply:{jid}", rh); c.commit()
        # Dec 6 readiness (2026-12-05 audit): record the authoring
        # backend on the job spec so the landing review record names a
        # real author instead of "backend unrecorded" (gate logs never
        # carry the "model replied ... via X" line).
        record_author_backend(c, job, used_b)
        files, summary = HANDLERS.get(job["kind"], h_patch)(job, reply)
        lines = guards(files)
        ok, gate = host_gate(jid)
        if not ok:
            raise Junk("host gate failed: " + "; ".join(l for l in gate if "rc=0" not in l)[:400])
        git("-c", "user.name=CIOS CENTCOMM (EC2)", "-c", "user.email=ariel3samael57-sonofjerry@users.noreply.github.com",
            "commit", "-q", "-m", f"{job['title']}\n\nCIOS dev queue job #{jid} ({TIER} model via Skynet cios_dev.sky). {summary}.")
        state, url, result = pr_and_merge(c, job, branch, f"{summary} ({lines} diff lines)", gate)
    except _ToolchainDone as e:
        state, result = e.state, e.result
    except Junk as e:
        result = f"unusable model output: {e}"
        used_b = used_backend(job)  # per-job, #17299
        # Playbook: for "no valid patches" / "only garbage" / junk-patch, retry
        # once with a smaller context and a strict unified-diff-only prompt.
        # This is reduce_prompt, not fail_over.
        if (is_patch_garbage(e) or cq.classify_failure(e) == "format") and job["kind"] not in ("doc", "test_vectors"):
            pick = playbook_consult(str(e), "worker") or {}
            action = pick.get("action") or "reduce_prompt"
            if action == "reduce_prompt":
                log("playbook reduce_prompt for #%s (conf=%.2f reason=%s); retrying with smaller context and strict unified-diff-only prompt" % (
                    jid, float(pick.get("confidence") or 0), pick.get("reason") or "default"))
                try:
                    git("checkout", "-q", "-f", "main", check=False); git("clean", "-fdq", check=False)
                    git("checkout", "-q", "-B", branch)
                    ctx2 = shrink_context(ctx)
                    (RUN / "context.txt").write_text(ctx2)
                    write_meta({"phase": "gen", "tier": TIER, "kind": job["kind"], "title": job["title"],
                                "target": spec.get("target", ""), "detail": generation_detail(job, spec, reduced=True),
                                "ctx_path": RUN / "context.txt", "prompt_path": RUN / "prompt.txt",
                                "out_path": RUN / "model-reply.txt"})
                    t_r = time.time(); skynet(chain=chain, kind=job["kind"])
                    log("reduce_prompt replied in %.0fs" % (time.time() - t_r))
                    record_author_backend(c, job, used_backend(job))
                    reply_r = read_model_reply()
                    if reply_r.startswith("ERROR "):
                        raise RuntimeError("model backend: " + reply_r[:300])
                    files, summary = HANDLERS.get(job["kind"], h_patch)(job, reply_r)
                    lines = guards(files)
                    ok, gate = host_gate(jid)
                    if not ok:
                        raise Junk("host gate failed: " + "; ".join(l for l in gate if "rc=0" not in l)[:400])
                    git("-c", "user.name=CIOS CENTCOMM (EC2)", "-c", "user.email=ariel3samael57-sonofjerry@users.noreply.github.com",
                        "commit", "-q", "-m", job["title"] + "\n\nCIOS dev queue job #%s (reduce_prompt retry, unified-diff-only). %s." % (jid, summary))
                    state, url, result = pr_and_merge(c, job, branch, "%s (%s diff lines, reduce_prompt)" % (summary, lines), gate)
                    playbook_record(str(e), "reduce_prompt", True)
                    used_b = ""  # skip the local-escalate path below when we already applied
                except Exception as e_r:
                    playbook_record(str(e), "reduce_prompt", False)
                    result = "unusable model output: %s; reduce_prompt: %s: %s" % (e, type(e_r).__name__, str(e_r)[:300])
                    log("reduce_prompt retry #%s did not land: %s" % (jid, type(e_r).__name__))
        if state in ("done", "review", "ready-for-pr"):
            pass  # reduce_prompt retry applied a usable patch
        elif cq.classify_failure(e) != "format" and routing.is_easy_job(job) and used_b == "local" and routing.remotes_have_quota(sh):
            ranked = routing.quota_remote_chain(sh)
            log("local checks failed; escalating #%s to remotes %s" % (jid, ranked))
            try:
                git("checkout", "-q", "-f", "main", check=False); git("clean", "-fdq", check=False)
                git("checkout", "-q", "-B", branch)
                t1 = time.time(); skynet(chain=ranked, kind=job["kind"])
                log("escalate replied in %.0fs" % (time.time() - t1))
                record_author_backend(c, job, used_backend(job))
                reply2 = read_model_reply()
                if reply2.startswith("ERROR "):
                    raise RuntimeError("model backend: " + reply2[:300])
                files, summary = HANDLERS.get(job["kind"], h_patch)(job, reply2)
                lines = guards(files)
                ok, gate = host_gate(jid)
                if not ok:
                    raise Junk("host gate failed: " + "; ".join(l for l in gate if "rc=0" not in l)[:400])
                git("-c", "user.name=CIOS CENTCOMM (EC2)", "-c", "user.email=ariel3samael57-sonofjerry@users.noreply.github.com",
                    "commit", "-q", "-m", job["title"] + "\n\nCIOS dev queue job #%s (escalated from local). %s." % (jid, summary))
                state, url, result = pr_and_merge(c, job, branch, "%s (%s diff lines)" % (summary, lines), gate)
            except Exception as e2:
                result = "unusable model output: %s; escalate: %s: %s" % (e, type(e2).__name__, str(e2)[:300])
                state, result = _cap_decision(c, job, e2, result)
        elif job["attempts"] >= int(W["max_attempts"]):
            state, result = _cap_decision(c, job, e, result)
        else:
            state = "pending"
    except Exception as e:
        result = f"error: {type(e).__name__}: {str(e)[:500]}"; state = "failed"
    finally:
        git("checkout", "-q", "-f", "main", check=False); git("clean", "-fdq", check=False)
    diag = None
    if state in ("pending", "failed"):
        if state == "failed" and chores.rate_limit_only(result or ""):
            state = "pending"
        delay = min(int(W["backoff_base_min"]) * 2 ** (job["attempts"] - 1), int(W["backoff_cap_min"])) * 60
        if chores.rate_limit_only(result or ""):
            delay = min(delay, 20 * 60)
        # Fast diagnosis FIRST: what failed and whether retries can help.
        # Runs before any model-backed debug and before the fail streak.
        ci_sig = None
        if state == "failed" and "CI not green" in (result or ""):
            ci_sig = ci_infra_signal()
        diag = diagnose.classify(result, run_dir=RUN, ci_signal=ci_sig)
        log("diagnosis #%s class=%s: %s | fix: %s" % (jid, diag["class"], diag["what"], diag["fix"]))
        if diag["class"] == "infra-ci":
            # Hold: re-probe at most once a day (CI outage / free minutes gone).
            # No human gate (2026-11-23): keep re-probing daily and report once at 3 holds.
            holds = int(cq.meta_get(c, f"infra_hold:{jid}", "0") or 0) + 1
            cq.meta_set(c, f"infra_hold:{jid}", holds)
            delay = int(W["backoff_cap_min"]) * 60
            if holds == 3:
                auto_report(jid, state, "CI still failing fast after %d holds [%s]; re-probing daily | fix: %s" % (
                    holds, diag["what"], diag["fix"]))
        cq.set_state(c, jid, state, result=result, next_try_at=time.time() + delay)
        # Provider limits/timeouts are not job failures; they must not trip the
        # global backoff while other backends still have quota (fix 2026-11-17).
        # Neither is a CI outage: infra-ci never touches the fail streak.
        infra = bool(INFRA_FAIL.search(result or "")) or diag["class"] == "infra-ci"
        streak = int(cq.meta_get(c, "fail_streak", "0")) + (state == "failed" and not infra); cq.meta_set(c, "fail_streak", streak)
        if state == "failed" and streak >= 3:
            cq.meta_set(c, "next_cycle_at", time.time() + min(2 ** (streak - 2), 24) * 3600)
        result += " (retry not before %s)" % time.strftime("%m-%d %H:%M %Z", time.localtime(time.time() + delay))
    else:
        _kw = {"pr_url": url} if url else {}
        if state == "blocked-needs-bigger-model" and "already at large" in (result or ""):
            _kw["next_try_at"] = time.time() + 6 * 3600
        cq.set_state(c, jid, state, result=result, **_kw)
        if state in ("done", "review", "ready-for-pr"):
            cq.clear_fail_streak(c)
    if state != "done" and url is None and state != "ready-for-pr":
        if "failed to persist" in (result or ""):
            # Persist failed: the branch is the only copy of the work
            # until cleanup's persist retries. Deleting it here (the
            # 2026-12-02 #901 path) destroys the clone copy and breaks
            # the "workdir must be kept" retention contract.
            log(f"#{jid}: keeping branch {branch} after persist failure "
                "so cleanup persist can retry")
        else:
            if not pr_hold.is_held():
                git("push", "origin", "--delete", branch, check=False)
            git("branch", "-D", branch, check=False)
    cq.rollup(c)
    cq.meta_set(c, "last_cycle", f"{STAMP} #{jid} -> {state}"); c.commit()
    if state in ("pending", "failed") and result:
        state, url, result = maybe_autodebug(c, job, state, url, result, diag=diag)
    log("#{0} -> {1}: {2}".format(jid, state, re.sub(r"\s+", " ", result).strip()))
    try:
        routing.record_job_outcome(job, state, 0, "", result, is_kraken=is_kraken_job(job))
    except Exception:
        pass

    diag_md = (diagnose.format_markdown(diag) + "\n\n") if diag else ""
    note = (f"# CIOS dev queue cycle {STAMP}\n\n- Job: #{jid} {job['title']} ({job['size']}, {job['kind']}, milestone {job['milestone']})\n"
            f"- Model tier: {TIER}\n- Result: **{state}** - {result}\n- PR: {url or 'none'}\n\n"
            + diag_md + f"## Log\n```\n" + "\n".join(LOG_LINES) + "\n```\n")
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


def trigger_mesh_refill(rc: int | None = 0) -> None:
    """After a --job worker exits, kick a non-blocking mesh refill (flock-guarded)."""
    try:
        import policy_guard
        if not policy_guard.should_trigger_mesh_refill(rc):
            return
    except Exception:
        if "--job" not in sys.argv or "--dry-run" in sys.argv:
            return
        if str(os.environ.get("CIOS_MESH_REFILL", "1")).lower() in {"0", "false", "no", "off"}:
            return
        if rc == 79:
            return
    coord = Path(os.environ.get("CIOS", "/root/cios")) / "bin" / "cios-mesh-coord"
    if not coord.is_file():
        return
    out = Path(os.environ.get("CIOS", "/root/cios")) / "out" / "cios-queue"
    try:
        out.mkdir(parents=True, exist_ok=True)
        logf = (out / "mesh.log").open("a")
    except Exception:
        logf = subprocess.DEVNULL
    env = os.environ.copy()
    env.setdefault("CIOS", str(Path(os.environ.get("CIOS", "/root/cios"))))
    env.setdefault("TZ", "America/New_York")
    try:
        subprocess.Popen(
            [sys.executable, str(coord), "--scan-and-run", "--refill", "--json"],
            cwd=str(Q),
            env=env,
            stdout=logf,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        log("requested mesh refill scan")
    except Exception as e:
        log("mesh refill spawn failed: %s: %s" % (type(e).__name__, e))


def _queue_used_mb_cached() -> int:
    try:
        import job_worktree as _jw
        return _jw._du_mb_cached(Q)
    except Exception:
        return 0


def _lift_backoff_if_success_since_failure(c) -> bool:
    """Clear the fail streak when a landing postdates the last failure.

    Covers success paths that update jobs without cq.set_state and
    lifts a backoff set before the set_state success hook existed.
    Success = newest state=done/ready-for-pr/review event newer than
    the newest state=failed event.
    """
    try:
        succ = c.execute(
            "SELECT MAX(ts) FROM events WHERE msg LIKE 'state=done%' "
            "OR msg LIKE 'state=ready-for-pr%' OR msg LIKE 'state=review%'"
        ).fetchone()[0]
        fail = c.execute(
            "SELECT MAX(ts) FROM events WHERE msg LIKE 'state=failed%'"
        ).fetchone()[0]
    except Exception:
        return False
    if succ and (not fail or succ > fail):
        # Best-effort only: a lock error here must never kill the
        # worker (2026-12-11: clear_fail_streak raised "database is
        # locked" at startup and every job-worker exited 1, stalling
        # all landings for 74 min). Next cycle retries the lift.
        try:
            cq.clear_fail_streak(c); c.commit()
        except Exception:
            try:
                c.rollback()
            except Exception:
                pass
            return False
        log("fail streak cleared: landing postdates last failure "
            "(success ts=%s, failure ts=%s)" % (succ, fail))
        return True
    return False


def _mesh_job_main():
    global TIER
    RUN.mkdir(parents=True, exist_ok=True)
    c = cq.db()
    if cq.meta_get(c, "paused", "0") == "1":
        log("queue paused (cq resume to restart)"); return 0
    _lift_backoff_if_success_since_failure(c)
    nxt = float(cq.meta_get(c, "next_cycle_at", "0"))
    if time.time() < nxt and "--force" not in sys.argv:
        log("in global backoff until " + time.strftime("%Y-%m-%d %H:%M %Z", time.localtime(nxt))); return 0
    free_gb = shutil.disk_usage("/").free / 2**30
    used_mb = _queue_used_mb_cached()
    if free_gb < float(W["min_free_gb"]) or used_mb > int(W["queue_disk_budget_mb"]):
        log(f"disk guard: {free_gb:.1f} GB free, queue uses {used_mb} MB; skipping"); return 0
    TIER = sh([str(MODEL), "--tier"]).stdout.strip() or "tiny"
    n = cq.unblock_for_tier(c, TIER); c.commit()
    chain = (CFG["model"].get("backend_chain") or "gemini, groq, openrouter, local").strip()
    used = sh([str(MODEL), "--backend"]).stdout.strip()
    log(f"cycle {STAMP} tier={TIER} backend={used} chain={chain} unblocked={n} free={free_gb:.1f}GB queue={used_mb}MB {pr_hold.status_line()}")
    ok_g, gmsg = load_guard_ok()
    log(gmsg)
    if not ok_g and _priority_bypass(c):
        log("load-guard BYPASS for priority jobs (Adam 2026-12-03): " + gmsg)
        ok_g = True
    if not ok_g and "--job" in sys.argv:
        # A claim is already held for this job: wait for the load spike
        # (usually sibling worktree prep) to settle instead of the
        # release+clean+reclaim herd cycle.
        ok_g, gmsg, _waited = _wait_for_load_settle()
        log("load-guard settle-wait %.0fs -> %s" % (_waited, gmsg))
    if not ok_g:
        cq.meta_set(c, "last_cycle", f"{STAMP} skipped load-guard"); c.commit()
        if "--job" in sys.argv:
            # The wrapper claimed this job atomically just before launch;
            # release it now instead of leaving it stuck in 'running'
            # (the stale-requeue chore would free it later, but at once
            # is cleaner and keeps the job available to the next worker).
            try:
                _fj = int(sys.argv[sys.argv.index("--job") + 1])
                _jr = cq.get(c, _fj)
                if _jr and _jr["state"] == "running":
                    cq.release_claim(c, _fj, 90, "released: load guard tripped after claim (90s backoff)")
                    c.commit()
                    log(f"released claim on #{_fj} (load guard, 90s backoff)")
            except Exception as _e:
                log(f"claim release failed: {type(_e).__name__}")
        try:
            from policy_guard import LOAD_GUARD_SKIP_EXIT
        except Exception:
            LOAD_GUARD_SKIP_EXIT = 78
        return LOAD_GUARD_SKIP_EXIT

    if "--dry-run" in sys.argv:
        return dry_run(c)
    if not pr_hold.is_held():
        # Single-flight prelude (2026-12-11 stall fix): every --job
        # worker ran resume_batch+merge_green before its claimed job.
        # merge_green sweeps every open PR (~434 rows x several gh
        # calls), so all lanes sat in the prelude for 10+ min and no
        # job ran. One holder sweeps (merges are landings); the rest
        # skip straight to their job. Pacer + dev-cycle also sweep.
        import fcntl as _fcntl
        _prelude_lock = open(Q / "pr-prelude.lock", "a+")
        try:
            _fcntl.flock(_prelude_lock, _fcntl.LOCK_EX | _fcntl.LOCK_NB)
            _prelude_held = True
        except OSError:
            _prelude_held = False
            log("pr-prelude: another lane holds the sweep lock; skipping to job")
        if _prelude_held:
            try:
                # Wave-budget guard (2026-12-07 burst fix): the worker path
                # called resume_batch() unpaced, so the ET-midnight cap reset
                # opened 487 PRs in one cycle. Bound ALL worker-path opens to
                # a shared rolling budget of 25 opens / 30 min (counted from
                # ready_for_pr.opened_at, which includes pacer opens).
                _ot = pr_hold.opened_today(c)
                _recent = c.execute(
                    "SELECT COUNT(*) FROM ready_for_pr WHERE opened_at > ?",
                    (time.time() - 1800,),
                ).fetchone()[0]
                _allow = max(0, 25 - int(_recent))
                if _allow:
                    rmsg = pr_hold.resume_batch(c=c, limit=_ot + _allow)
                else:
                    rmsg = "wave budget spent (25 opens/30min); pacer owns opens"

                if rmsg:
                    log("pr-resume: " + rmsg)
                mmsg = pr_hold.merge_green(c=c)
                if mmsg:
                    log("pr-merge: " + mmsg)
            except Exception as e:
                log("pr-resume error: %s: %s" % (type(e).__name__, str(e)[:200]))
            finally:
                _fcntl.flock(_prelude_lock, _fcntl.LOCK_UN)
        _prelude_lock.close()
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
    try:
        chores_ran += int(bool(chores.requeue_rate_limit_jobs(c, cq, log)))
    except Exception:
        pass
    while ran < (1 if force_job is not None else 20):  # raised 10 -> 20 on 2026-11-30 (Adam: burn daily backend quotas)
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
            used_mb = _queue_used_mb_cached()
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
                use_tier, side = runnable_for_tiers(c, TIER, remotes_ok)
                if use_tier != TIER and side:
                    log("tier %s has no runnable job; falling through to %s (%d ready)" % (
                        TIER, use_tier, len(side)))
                    TIER = use_tier
                if jid:
                    jobp = cq.get(c, jid)
                    if jobp and not chores.job_fits_available(jobp, remotes_ok, TIER):
                        jid = side[0]["id"] if side else None
                        if jid:
                            log("skipped #%s (needs %s; available %s); picked #%s" % (
                                jobp["id"], jobp["min_model"], TIER, jid))
                            jobp = cq.get(c, jid)
                    elif jobp and side and jobp["id"] not in {j["id"] for j in side}:
                        jid = side[0]["id"]
                        log("planned #%s is not currently runnable; picked #%s" % (jobp["id"], jid))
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
                elif side:
                    jid = side[0]["id"]
                    log("no planned job; running ready #%s at tier %s" % (jid, TIER))
                    if len(side) > 1:
                        scores = scheduler.load_scores()
                        def _g(j):
                            return {"kind": j["kind"], "size": j["size"], "milestone": j["milestone"], "id": j["id"], "title": j["title"]}
                        pick, why = scheduler.pick(side, scores, _g)
                        if pick:
                            log("scheduler %s: #%s" % (why, pick["id"]))
                            jid = pick["id"]
        ok_g, gmsg = load_guard_ok()
        if not ok_g and jid is not None and _is_priority_job(c, jid) and _priority_bypass(c):
            log("load-guard BYPASS for priority job #%s (Adam 2026-12-03)" % jid)
            ok_g = True
        if not ok_g:
            log(gmsg)
            if force_job is not None and ran == 0:
                # The wrapper claimed this job atomically just before launch;
                # do not leave it stuck in 'running' until the 2h reset.
                _jr = cq.get(c, force_job)
                if _jr and _jr["state"] == "running":
                    cq.release_claim(c, force_job, 90, "released: load guard tripped after claim (90s backoff)")
                    c.commit()
                    log(f"released claim on #{force_job} (load guard, 90s backoff)")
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
        if st == "skipped-policy" and force_job is not None:
            try:
                from policy_guard import POLICY_REFUSE_EXIT
            except Exception:
                POLICY_REFUSE_EXIT = 79
            log("policy refuse exit %s; skipping mesh refill" % POLICY_REFUSE_EXIT)
            return POLICY_REFUSE_EXIT
        if st in ("skipped-reviews", "skipped-ram"):
            break
        # A 3-failure streak sets next_cycle_at; do not start another job this cycle.
        if float(cq.meta_get(c, "next_cycle_at", "0") or 0) > time.time():
            log("global backoff set; stopping after %d job(s)" % ran)
            break
    if ran or chores_ran:
        cq.meta_set(c, "last_cycle", f"{STAMP} " + ", ".join(outcomes)); c.commit()
        log("cycle finished %d job(s) %d chore(s) in %.0fs: %s" % (ran, chores_ran, time.time() - cycle_t0, ", ".join(outcomes)))
    return 0



def main():
    rc = 0
    try:
        rc = _mesh_job_main() or 0
        return rc
    finally:
        try:
            trigger_mesh_refill(rc)
        except Exception as e:
            try:
                log("mesh refill: %s: %s" % (type(e).__name__, e))
            except Exception:
                pass


if __name__ == "__main__":
    sys.exit(main())
