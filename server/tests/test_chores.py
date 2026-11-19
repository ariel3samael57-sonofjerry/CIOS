from conftest import QDIR, load_script, BIN


def test_rate_limit_only_and_difficulty():
    ch = load_script("chores_t", QDIR / "chores.py")
    assert ch.rate_limit_only("error: all backends failed: groq: 429 backoff 119s; speka: HTTP 403")
    assert ch.rate_limit_only("gemini: HTTP 503 (retry not before 11-18 10:22 EST)")
    assert not ch.rate_limit_only("unusable model output: corrupt patch at line 4")
    easy = {"min_model": "tiny", "size": "S", "attempts": 0, "id": 1, "title": "[tiny-ok] docs"}
    mid = {"min_model": "mid", "size": "S", "attempts": 2, "id": 2, "title": "[mid] ABI importer"}
    assert ch.job_fits_available(easy, remotes_ok=False, available_tier="tiny")
    assert not ch.job_fits_available(mid, remotes_ok=False, available_tier="tiny")
    assert ch.job_fits_available(mid, remotes_ok=True, available_tier="mid")
    ranked = ch.rank_ready([mid, easy], remotes_ok=False, available_tier="tiny")
    assert [j["id"] for j in ranked] == [1]


def test_load_guard_cpu_bands_and_taper():
    g = load_script("cios_load_guard_taper", BIN / "cios-load-guard")
    assert g.credit_cpu_bands(None) == (25.0, 45.0)
    assert g.credit_cpu_bands(30) == (25.0, 45.0)
    assert g.credit_cpu_bands(100) == (25.0, 45.0)
    low, high = g.credit_cpu_bands(0)
    assert low == 10.0 and high == 10.0
    low, high = g.credit_cpu_bands(15)
    assert 16 <= low <= 18 and 26 <= high <= 29
