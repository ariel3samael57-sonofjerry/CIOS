"""Seeded bad-spec tests for gate 1 (spec_gate). Run: python3 -m pytest test_spec_gate.py"""
import json, os, sqlite3, subprocess, sys
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import spec_gate as g

TREE = {"server/queue/cq.py", "server/queue/worker.py", "docs/os/overview.md", "krakenbot/decision.py",
        "kernel/vfs.c", "tests/test_x.py"}


def v(**kw):
    base = dict(title="t", size="S", min_model="tiny", kind="code",
                spec={"target": "", "detail": "Acceptance: tests pass. Evidence: output."}, tree=TREE)
    base.update(kw)
    return g.validate_spec(**base)


def test_clean_spec_passes_unchanged():
    f, r = v()
    assert r["ok"] and not r["corrections"]


def test_wrong_path_is_rewritten_when_unambiguous():
    f, r = v(spec={"target": "", "detail": "Fix decision logic in src/krakenbot/decision.py. Acceptance: x. Evidence: y."})
    assert r["ok"]
    assert "krakenbot/decision.py" in f["spec"]["detail"] and "src/krakenbot" not in f["spec"]["detail"]
    assert any("decision.py" in c for c in r["corrections"])


def test_nonexistent_file_in_existing_dir_is_rejected():
    f, r = v(spec={"target": "", "detail": "Refactor krakenbot/nosuchfile.py. Acceptance: x. Evidence: y."})
    assert not r["ok"] and any("nosuchfile.py" in e for e in r["errors"])


def test_to_be_created_path_is_allowed():
    f, r = v(spec={"target": "docs/os/new-gate.md", "detail": "Create docs/os/brand-new.md as design. Acceptance: x. Evidence: y."})
    assert r["ok"], r


def test_dangling_import_rejected():
    f, r = v(spec={"target": "", "detail": "Use\nfrom nonexistent_pkg_zz.helpers import thing\nin the worker. Acceptance: x. Evidence: y."})
    assert not r["ok"] and any("nonexistent_pkg_zz" in e for e in r["errors"])


def test_backticked_dangling_import_rejected():
    f, r = v(spec={"target": "", "detail": "Use `from nonexistent_pkg_zz.helpers import thing` there. Acceptance: x. Evidence: y."})
    assert not r["ok"]


def test_prose_import_word_is_not_an_import():
    f, r = v(spec={"target": "", "detail": "We import data from the feed and import results later. Acceptance: x. Evidence: y."})
    assert r["ok"], r


def test_env_off_beats_strict(monkeypatch):
    monkeypatch.setenv("CIOS_SPEC_GATE", "off")
    out = g.diagnose_for_add(None, "t", "ZZ", "tiny", "banana", {"detail": "x"}, gate="strict")
    assert out[4] is None


def test_stdlib_and_repo_imports_resolve():
    f, r = v(spec={"target": "", "detail": "import json\nfrom server.queue import cq\nAcceptance: x. Evidence: y."})
    assert r["ok"], r


def test_missing_acceptance_and_evidence_added_in_place():
    f, r = v(spec={"target": "", "detail": "Just do the thing."})
    assert r["ok"]
    d = f["spec"]["detail"]
    assert "Acceptance:" in d and "Evidence:" in d
    assert "added missing Acceptance line" in r["corrections"] and "added missing Evidence line" in r["corrections"]


def test_bad_kind_size_model():
    f, r = v(kind="banana")
    assert not r["ok"] and any("kind" in e for e in r["errors"])
    f, r = v(size="XXL"); assert not r["ok"]
    f, r = v(min_model="huge"); assert not r["ok"]
    f, r = v(size="s", min_model="Mid"); assert r["ok"] and f["size"] == "S" and f["min_model"] == "mid"


def test_secret_path_refused():
    f, r = v(spec={"target": "", "detail": "Read config/.env and copy. Acceptance: x. Evidence: y."})
    assert not r["ok"] and any("secret" in e for e in r["errors"])


def test_dangling_job_reference():
    c = sqlite3.connect(":memory:"); c.execute("CREATE TABLE jobs(id INTEGER PRIMARY KEY)"); c.execute("INSERT INTO jobs(id) VALUES (5)")
    f, r = g.validate_spec(title="t", size="S", min_model="tiny", kind="code", tree=TREE, jobs_conn=c,
                           spec={"target": "", "detail": "Follow up job #5 and job #999. Acceptance: x. Evidence: y."})
    assert not r["ok"] and any("#999" in e for e in r["errors"]) and not any("#5 " in e for e in r["errors"])


def test_strict_mode_raises_and_correct_mode_keeps_job(monkeypatch):
    bad = {"target": "", "detail": "Refactor krakenbot/nosuchfile.py"}
    monkeypatch.setattr(g, "repo_tree", lambda *a, **k: TREE)
    with pytest.raises(g.SpecRejected) as ei:
        g.diagnose_for_add(None, "t", "S", "tiny", "code", bad, gate="strict")
    assert "nosuchfile.py" in str(ei.value)
    s, m, k, spec, rep = g.diagnose_for_add(None, "t", "S", "tiny", "code", bad, gate="correct")
    assert spec["gate1_unresolved"] and "Acceptance:" in spec["detail"]


def test_off_mode_is_noop():
    out = g.diagnose_for_add(None, "t", "ZZ", "tiny", "banana", {"detail": "x"}, gate="off")
    assert out[0] == "ZZ" and out[4] is None


def test_gate_bug_fails_open(monkeypatch):
    monkeypatch.setattr(g, "validate_spec", lambda **k: 1 / 0)
    s, m, k, spec, rep = g.diagnose_for_add(None, "t", "S", "tiny", "code", {"detail": "x"}, gate="strict")
    assert rep["ok"] and spec == {"detail": "x"}


def test_add_job_integration(tmp_path, monkeypatch):
    """Wired into a cq-shaped add_job: corrections land in events, strict rejects before INSERT."""
    c = sqlite3.connect(":memory:")
    c.executescript("CREATE TABLE jobs(id INTEGER PRIMARY KEY, spec TEXT); CREATE TABLE events(id INTEGER PRIMARY KEY, job_id INT, ts REAL, msg TEXT);")
    monkeypatch.setattr(g, "repo_tree", lambda *a, **k: TREE)

    def add_job(spec, gate):
        s, m, k, spec, rep = g.diagnose_for_add(c, "t", "S", "tiny", "code", spec, gate=gate)
        cur = c.execute("INSERT INTO jobs(spec) VALUES (?)", (json.dumps(spec),))
        for x in (rep or {}).get("corrections", []):
            c.execute("INSERT INTO events(job_id,ts,msg) VALUES (?,0,?)", (cur.lastrowid, "gate1 fixed: " + x))
        return cur.lastrowid

    jid = add_job({"detail": "in src/krakenbot/decision.py"}, "correct")
    assert c.execute("SELECT count(*) FROM events WHERE job_id=? AND msg LIKE 'gate1 fixed:%'", (jid,)).fetchone()[0] >= 2
    with pytest.raises(g.SpecRejected):
        add_job({"detail": "Refactor krakenbot/nosuchfile.py"}, "strict")
    assert c.execute("SELECT count(*) FROM jobs").fetchone()[0] == 1


# --- canonical paths (job #17279): path-pollution class ---------------------
@pytest.mark.parametrize("raw,canon", [
    ("root/cios/security/siege-intel/nation/run_match.sh",
     "server/security/siege-intel/nation/run_match.sh"),
    ("~/cios/queue/worker.py", "server/queue/worker.py"),
    ("cios/security/siege-intel/nation/run_match.sh",
     "server/security/siege-intel/nation/run_match.sh"),
    ("/root/cios/bin/cios-tool", "server/bin/cios-tool"),
    ("/root/queue/cq.py", "server/queue/cq.py"),
    ("root/queue/cq.py", "server/queue/cq.py"),
    ("/security/siege-intel/nation/run_match.sh",
     "server/security/siege-intel/nation/run_match.sh"),
    ("/docs/os/overview.md", "docs/os/overview.md"),
    ("queue/worker.py", "server/queue/worker.py"),
    ("bin/cios-tool.sh", "server/bin/cios-tool.sh"),
    ("security/siege-intel/nation/run_match.sh",
     "server/security/siege-intel/nation/run_match.sh"),
    ("botlib/helper.py", "server/botlib/helper.py"),
    ("scheduler/schedule.ini", "server/scheduler/schedule.ini"),
    ("/etc/systemd/system/cios-x.service", "server/systemd/cios-x.service"),
    ("/root/cios/forexbot/paper_loop.py", "server/forexbot/paper_loop.py"),
    ("cios/kernel/vfs.c", "kernel/vfs.c"),
    ("root/cios/docs/os/overview.md", "docs/os/overview.md"),
    ("./docs/os/overview.md", "docs/os/overview.md"),
])
def test_polluted_target_normalized_to_canonical(raw, canon):
    f, r = v(spec={"target": raw, "detail": "Acceptance: x. Evidence: y."})
    assert r["ok"], r
    assert f["spec"]["target"] == canon
    assert any("canonical path" in c for c in r["corrections"])


@pytest.mark.parametrize("raw", ["/etc/passwd", "/usr/bin/python3",
                                 "../outside.py", "root/random/x.py",
                                 "~/random/x.py", "/root/other/x.py"])
def test_unmappable_host_target_rejected_and_cleared(raw):
    f, r = v(spec={"target": raw, "detail": "Acceptance: x. Evidence: y."})
    assert not r["ok"] and any("target" in e for e in r["errors"])
    assert f["spec"]["target"] == ""  # never queued as written, even non-strict


@pytest.mark.parametrize("raw", ["server/queue/worker.py", "docs/os/overview.md",
                                 "kernel/vfs.c", "krakenbot/decision.py",
                                 "forexbot/paper_loop.py", "tests/test_x.py"])
def test_legit_target_passes_unchanged(raw):
    f, r = v(spec={"target": raw, "detail": "Acceptance: x. Evidence: y."})
    assert r["ok"], r
    assert f["spec"]["target"] == raw
    assert not any("canonical" in c for c in r["corrections"])


def test_polluted_detail_paths_rewritten():
    f, r = v(spec={"target": "server/security/siege-intel/nation/run_match.sh",
                   "detail": "Fix root/cios/security/siege-intel/nation/run_match.sh and "
                             "~/cios/queue/worker.py, not queue/cq.py. "
                             "Acceptance: x. Evidence: y."})
    assert r["ok"], r
    d = f["spec"]["detail"]
    assert "root/cios" not in d and "~/cios" not in d
    assert "server/security/siege-intel/nation/run_match.sh" in d
    assert "server/queue/worker.py" in d and "server/queue/cq.py" in d


def test_unit_targets_canonicalized():
    f, r = v(spec={"target": "", "detail": "Acceptance: x. Evidence: y.",
                   "units": [{"type": "code", "target": "cios/queue/worker.py"}]})
    assert r["ok"], r
    assert f["spec"]["units"][0]["target"] == "server/queue/worker.py"
