import json
from conftest import BIN, QDIR, load_script


def test_normalize_signature_strips_ids_paths_numbers():
    el = load_script("cios_error_learn_t", BIN / "cios-error-learn")
    a = el.normalize_signature(
        "2026-11-18 09:20:38 EST #278 -> failed: error: RuntimeError: "
        "cios-model: all backends failed: groq: 429 backoff 119s; speka: HTTP 403"
    )
    b = el.normalize_signature(
        "2026-11-18 07:40:07 EST #265 -> failed: error: RuntimeError: "
        "cios-model: all backends failed: groq: 429 backoff 239s; speka: HTTP 403"
    )
    assert a == b
    assert "#278" not in a and "119" not in a
    assert "all backends failed" in a


def test_consult_bandit_picks_best_and_records(tmp_path, monkeypatch):
    el = load_script("cios_error_learn_t2", BIN / "cios-error-learn")
    book_path = tmp_path / "playbook.json"
    monkeypatch.setattr(el, "PLAYBOOK", book_path)
    book = el._empty_book()
    rec = el._ensure_sig(book, "groq: http 429")
    rec["actions"] = {
        "backoff_provider": {"success": 6, "failure": 1},
        "fail_over": {"success": 1, "failure": 4},
    }
    el.save_playbook(book, book_path)
    class R:
        def random(self): return 0.99  # no explore
        def choice(self, xs): return xs[0]
    pick = el.consult("groq: http 429", context="model", epsilon=0.0, rng=R(), book=book)
    assert pick["action"] == "backoff_provider" and pick["explore"] is False
    el.record_outcome("groq: http 429", "backoff_provider", True, path=book_path)
    saved = json.loads(book_path.read_text())
    assert saved["signatures"]["groq: http 429"]["actions"]["backoff_provider"]["success"] == 7


def test_heuristic_and_scan(tmp_path):
    el = load_script("cios_error_learn_t3", BIN / "cios-error-learn")
    assert el.heuristic_action("speka: HTTP 403 quota") == "backoff_provider"
    assert el.heuristic_action("prompt exceeds 16384") == "reduce_prompt"
    log = tmp_path / "cycle.log"
    log.write_text(
        "2026-11-18 09:20:38 EST #278 -> failed: groq: 429 backoff 119s; speka: HTTP 403\n"
        "2026-11-18 09:20:44 EST #279 -> failed: speka: 429 backoff 53s\n"
        "cycle finished 3 job(s)\n"
    )
    counts = el.scan_logs([log])
    assert counts and sum(counts.values()) >= 2
