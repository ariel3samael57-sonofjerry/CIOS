import json, time, pytest


def test_chat_openai_none_content_raises_provider_error(model, monkeypatch):
    monkeypatch.setattr(model, "_http_json", lambda *a, **k: (200, {"choices": [{"message": {"content": None}}]}))
    with pytest.raises(model.ProviderError) as e:
        model.chat_openai("u", "m", "p", 10, 5, "k", "openrouter")
    assert e.value.status == 200


def test_chat_openai_strips_think(model, monkeypatch):
    monkeypatch.setattr(model, "_http_json", lambda *a, **k: (200, {"choices": [{"message": {"content": "<think>x</think>OK"}}]}))
    assert model.chat_openai("u", "m", "p", 10, 5, "k", "groq") == "OK"


def test_shrink_prompt_keeps_head_and_tail(model):
    p = "HEAD" + "x" * 50000 + "TAIL"
    s = model.shrink_prompt(p, 10000)
    assert len(s) <= 10000 and s.startswith("HEAD") and s.endswith("TAIL")
    assert model.shrink_prompt("short", 100) == "short"


def test_backoff_short_without_retry_after(model, tmp_path, monkeypatch):
    monkeypatch.setattr(model, "USAGE_PATH", tmp_path / "u.json")
    rec = model.record_attempt("groq", retry_after=None, backoff=True, jitter=False)
    assert rec["backoff_until"] - time.time() <= 125
    rec = model.record_attempt("groq", retry_after=7, backoff=True, jitter=False)
    assert rec["backoff_until"] - time.time() <= 8


def test_quota_ranking_most_remaining_first(model, monkeypatch):
    rem = {"groq": 150, "openrouter": 4, "gemini": 0, "xai": 0}
    monkeypatch.setattr(model, "remaining_today", lambda m, b: rem.get(b, 0))
    monkeypatch.setattr(model, "key_for", lambda m, b: True)
    monkeypatch.setattr(model, "under_cap", lambda m, b: (True, {}))
    assert model.quota_ranked_remotes({}) == ["groq", "openrouter"]
    rem.update(openrouter=150)
    assert model.quota_ranked_remotes({})[0] == "groq"  # tie-break groq first


def test_quota_ranking_skips_benched(model, monkeypatch):
    rem = {"groq": 150, "openrouter": 40, "gemini": 10}
    monkeypatch.setattr(model, "remaining_today", lambda m, b: rem.get(b, 0))
    monkeypatch.setattr(model, "key_for", lambda m, b: True)
    def under(m, b):
        return (False, {"backoff_until": 9e12}) if b == "groq" else (True, {})
    monkeypatch.setattr(model, "under_cap", under)
    assert model.quota_ranked_remotes({}) == ["openrouter", "gemini"]


def test_groq_413_shrinks_and_retries(model, tmp_path, monkeypatch):
    monkeypatch.setattr(model, "USAGE_PATH", tmp_path / "u.json")
    monkeypatch.setattr(model, "key_for", lambda m, b: "k")
    sizes = []
    def fake(url, mdl, prompt, n, timeout, key, backend, extra_headers=None):
        sizes.append(len(prompt))
        if len(sizes) == 1:
            raise model.ProviderError("groq", 413, "too large")
        return "fine"
    monkeypatch.setattr(model, "chat_openai", fake)
    m = {"groq_max_prompt_chars": "14000", "groq_min_interval_sec": "0"}
    assert model.run_backend(m, "groq", "a" * 40000, 4096, 30) == "fine"
    assert sizes[0] <= 14000 and sizes[1] < sizes[0]


def test_with_deadline_interrupts(model):
    with pytest.raises(model.CallTimeout):
        model.with_deadline(1, time.sleep, 3)


def test_github_disabled_by_default(model):
    assert model.key_for({"github_enabled": "false"}, "github") is None


def test_non_json_200_is_not_a_completion(model, monkeypatch):
    import io
    class R(io.BytesIO):
        status = 200
        def __enter__(self): return self
        def __exit__(self, *a): return False
    monkeypatch.setattr(model.urllib.request, "urlopen", lambda *a, **k: R(b"OK\r\n"))
    with pytest.raises(model.ProviderError):
        model._http_json("https://x", b"{}", {}, 5, "github")


def _speka_env(model, tmp_path, monkeypatch):
    monkeypatch.setattr(model, "USAGE_PATH", tmp_path / "u.json")
    monkeypatch.setattr(model, "SPEKA_PRICING", tmp_path / "p.json")
    monkeypatch.setattr(model, "key_for", lambda m, b: "k")
    monkeypatch.setattr(model, "speka_pricing", lambda m, k, mdl: (0.2, 0.6, "operational"))
    return {"speka_model": "a/x", "speka_model_alt": "b/y", "speka_month_budget_usd": "0.90",
            "speka_daily_budget_usd": "0.03", "speka_est_call_usd": "0.0015"}


def test_speka_cost_tracking(model, tmp_path, monkeypatch):
    m = _speka_env(model, tmp_path, monkeypatch)
    def fake(url, mdl, prompt, n, timeout, key, backend, extra_headers=None, usage_out=None, extra_body=None):
        assert extra_body == {"stream": False}
        usage_out.update(prompt_tokens=1000, completion_tokens=500)
        return "5"
    monkeypatch.setattr(model, "chat_openai", fake)
    assert model.run_backend(m, "speka", "2+3?", 64, 10) == "5"
    _, rec = model.speka_spend()
    assert abs(rec["usd"] - (1000 * 0.2 + 500 * 0.6) / 1e6) < 1e-9
    assert model.speka_calls_left(m) == int((0.03 - rec["day_usd"]) / 0.0015)


def test_speka_402_exhausts_month(model, tmp_path, monkeypatch):
    m = _speka_env(model, tmp_path, monkeypatch)
    def fake(*a, **k):
        raise model.ProviderError("speka", 402, "payment required")
    monkeypatch.setattr(model, "chat_openai", fake)
    with pytest.raises(model.ProviderError):
        model.run_backend(m, "speka", "hi", 64, 10)
    assert model.speka_left_usd(m) == 0 and model.speka_calls_left(m) == 0


def test_speka_daily_budget_stops(model, tmp_path, monkeypatch):
    m = _speka_env(model, tmp_path, monkeypatch)
    model.speka_add_cost(0.0299)
    assert model.speka_calls_left(m) == 0
    ok, rec = model.under_cap(m, "speka")
    assert not ok and rec.get("budget")


def test_speka_ranked_by_remaining_budget(model, tmp_path, monkeypatch):
    m = _speka_env(model, tmp_path, monkeypatch)
    m["speka_daily_cap"] = "60"
    monkeypatch.setattr(model, "key_for", lambda mm, b: "k" if b == "speka" else None)
    assert model.quota_ranked_remotes(m) == ["speka"]


def _cf_env(model, tmp_path, monkeypatch):
    monkeypatch.setattr(model, "USAGE_PATH", tmp_path / "u.json")
    monkeypatch.setattr(model, "CF_PRICING", tmp_path / "cp.json")
    monkeypatch.setattr(model, "key_for", lambda m, b: "tok")
    monkeypatch.setattr(model, "_read_key", lambda p: "0123456789abcdef0123456789abcdef")
    monkeypatch.setattr(model, "cf_pricing", lambda m, t, a, mdl: (0.35, 0.75))
    return {"cloudflare_model": "@cf/a", "cloudflare_model_alt": "@cf/b", "cloudflare_daily_neurons": "8000",
            "cloudflare_est_neurons_per_call": "180", "cloudflare_daily_cap": "40"}


def test_cloudflare_neurons_tracked_and_410_fails_over(model, tmp_path, monkeypatch):
    m = _cf_env(model, tmp_path, monkeypatch)
    seen = []
    def fake(url, mdl, prompt, n, timeout, key, backend, extra_headers=None, usage_out=None, extra_body=None):
        seen.append(mdl)
        if mdl == "@cf/a":
            raise model.ProviderError("cloudflare", 410, "deprecated")
        usage_out.update(prompt_tokens=80, completion_tokens=20, neurons=4.0)
        return "5"
    monkeypatch.setattr(model, "chat_openai", fake)
    assert model.run_backend(m, "cloudflare", "2+3?", 64, 10) == "5"
    assert seen == ["@cf/a", "@cf/b"]
    assert model.cf_spend()[1]["neurons"] == 4.0
    assert model.cf_calls_left(m) == int((8000 - 4) / 180)


def test_cloudflare_quota_4xx_stops_for_the_day(model, tmp_path, monkeypatch):
    m = _cf_env(model, tmp_path, monkeypatch)
    def fake(*a, **k):
        raise model.RateLimit("cloudflare", retry_after=None, body="you have used up your daily free allocation of 10,000 neurons")
    monkeypatch.setattr(model, "chat_openai", fake)
    with pytest.raises(model.RateLimit):
        model.run_backend(m, "cloudflare", "hi", 64, 10)
    assert model.cf_left_neurons(m) == 0
    assert not model.under_cap(m, "cloudflare")[0]


def _pol_env(model, tmp_path, monkeypatch):
    monkeypatch.setattr(model, "USAGE_PATH", tmp_path / "u.json")
    monkeypatch.setattr(model, "POL_PRICING", tmp_path / "pp.json")
    monkeypatch.setattr(model, "key_for", lambda m, b: "k")
    monkeypatch.setattr(model, "pol_pricing", lambda m, k, mdl: (0.15e-6, 0.6e-6, mdl == "paid/x"))
    monkeypatch.setattr(model, "_pol_get", lambda path, key: (_ for _ in ()).throw(OSError("offline")))
    return {"pollinations_model": "a/main", "pollinations_model_alt": "b/alt", "pollinations_daily_budget_pollen": "0.05",
            "pollinations_total_budget_pollen": "2.5", "pollinations_est_call_pollen": "0.002", "pollinations_daily_cap": "25"}


def test_pollinations_cost_and_empty_reply_failover(model, tmp_path, monkeypatch):
    m = _pol_env(model, tmp_path, monkeypatch)
    seen = []
    def fake(url, mdl, prompt, n, timeout, key, backend, extra_headers=None, usage_out=None, extra_body=None):
        seen.append(mdl)
        usage_out.update(prompt_tokens=1000, completion_tokens=100)
        if mdl == "a/main":
            raise model.ProviderError("pollinations", 200, "empty content")
        return "5"
    monkeypatch.setattr(model, "chat_openai", fake)
    assert model.run_backend(m, "pollinations", "2+3?", 64, 10) == "5"
    assert seen == ["a/main", "b/alt"]
    rec = model.pol_spend()[1]
    assert abs(rec["total"] - 2 * (1000 * 0.15e-6 + 100 * 0.6e-6)) < 1e-12


def test_pollinations_402_stops_until_next_day(model, tmp_path, monkeypatch):
    m = _pol_env(model, tmp_path, monkeypatch)
    def fake(*a, **k):
        raise model.ProviderError("pollinations", 402, "insufficient pollen balance")
    monkeypatch.setattr(model, "chat_openai", fake)
    with pytest.raises(model.ProviderError):
        model.run_backend(m, "pollinations", "hi", 64, 10)
    assert model.pol_left(m) == 0 and not model.under_cap(m, "pollinations")[0]


def test_pollinations_total_wallet_cap(model, tmp_path, monkeypatch):
    m = _pol_env(model, tmp_path, monkeypatch)
    data = model._usage_load(); data["pollinations_budget"] = {"total": 2.49}; model._usage_save(data)
    assert model.pol_calls_left(m) == 5  # 0.01 left / 0.002


def _eh_env(model, tmp_path, monkeypatch, live=None):
    monkeypatch.setattr(model, "USAGE_PATH", tmp_path / "u.json")
    monkeypatch.setattr(model, "EH_PRICING", tmp_path / "eh.json")
    (tmp_path / "eh.json").write_text(json.dumps({"ts": 9e12, "models": {"a:free": 1, "b:free": 1, "big:free": 3}}))
    monkeypatch.setattr(model, "key_for", lambda m, b: "k")
    monkeypatch.setattr(model, "eh_pace", lambda m: None)
    monkeypatch.setattr(model, "_eh_get", lambda path, key: {"rewards": {"free_usage_requests": live}} if live is not None else (_ for _ in ()).throw(OSError()))
    return {"electronhub_model": "a:free", "electronhub_model_alt": "b:free", "electronhub_daily_neutrinos": "8",
            "electronhub_neutrino_margin": "2", "electronhub_daily_cap": "8"}


def test_electronhub_free_only_and_empty_failover(model, tmp_path, monkeypatch):
    m = _eh_env(model, tmp_path, monkeypatch, live=10)
    seen = []
    def fake(url, mdl, prompt, n, timeout, key, backend, extra_headers=None, usage_out=None, extra_body=None):
        seen.append(mdl)
        if mdl == "a:free":
            raise model.ProviderError("electronhub", 200, "empty content")
        return "5"
    monkeypatch.setattr(model, "chat_openai", fake)
    assert model.run_backend(m, "electronhub", "2+3?", 64, 10) == "5"
    assert seen == ["a:free", "b:free"]
    assert model.eh_spend()[1]["neutrinos"] == 2   # failed requests also cost Neutrinos
    assert model.eh_left(m) == 6                    # min(8-2, 10-2-2)
    m["electronhub_model"] = "gpt-4o-mini"; m["electronhub_model_alt"] = ""
    with pytest.raises(model.ProviderError) as ei:
        model.run_backend(m, "electronhub", "hi", 64, 10)
    assert ei.value.status == 402 and len(seen) == 2   # paid model never called


def test_electronhub_phone_block_stops_and_429_cooldown(model, tmp_path, monkeypatch):
    m = _eh_env(model, tmp_path, monkeypatch, live=10)
    def rl(*a, **k):
        raise model.RateLimit("electronhub", retry_after=None, body="rate limit exceeded")
    monkeypatch.setattr(model, "chat_openai", rl)
    with pytest.raises(model.RateLimit) as ei:
        model.run_backend(m, "electronhub", "hi", 64, 10)
    assert ei.value.retry_after == 180
    def otp(*a, **k):
        raise model.ProviderError("electronhub", 403, "{'error': {'type': 'otp_required'}}")
    monkeypatch.setattr(model, "chat_openai", otp)
    with pytest.raises(model.ProviderError):
        model.run_backend(m, "electronhub", "hi", 64, 10)
    assert model.eh_left(m) == 0 and model.remaining_today(m, "electronhub") == 0


def test_electronhub_live_neutrinos_cap(model, tmp_path, monkeypatch):
    m = _eh_env(model, tmp_path, monkeypatch, live=3)
    model.eh_refresh(m, "k")
    assert model.eh_left(m) == 1 and model.eh_calls_left(m) == 1
    m["electronhub_model"] = "big:free"
    assert model.eh_calls_left(m) == 0


def test_pollinations_live_balance_caps_spend(model, tmp_path, monkeypatch):
    m = _pol_env(model, tmp_path, monkeypatch)
    m["pollinations_balance_margin"] = "0.03"
    monkeypatch.setattr(model, "_pol_get", lambda path, key: {"balance": 0.05, "accountBalance": {"total": 0.05, "tier": 0.05, "paid": 0}})
    assert model.pol_refresh_balance(m, "k", force=True) == 0.05
    model.pol_add(0.01)
    assert abs(model.pol_left(m) - 0.01) < 1e-9   # 0.05 - 0.01 spent since read - 0.03 margin
    assert model.pol_spend()[1]["balance_tier"] == 0.05


def test_electronhub_unverified_phone_skips_call(model, tmp_path, monkeypatch):
    m = _eh_env(model, tmp_path, monkeypatch)
    monkeypatch.setattr(model, "_eh_get", lambda path, key: {"rewards": {"free_usage_requests": 10}, "phone": {"verified": False}})
    called = []
    monkeypatch.setattr(model, "chat_openai", lambda *a, **k: called.append(1))
    with pytest.raises(model.ProviderError) as ei:
        model.run_backend(m, "electronhub", "hi", 64, 10)
    assert ei.value.status == 403 and not called and model.eh_left(m) == 0

def test_parse_retry_after_seconds_and_http_date(model):
    assert model.parse_retry_after("12") == 12
    # HTTP-date about 90s in the future
    import time
    from email.utils import formatdate
    future = formatdate(timeval=time.time() + 90, usegmt=True)
    ra = model.parse_retry_after(future)
    assert 70 <= ra <= 110
    assert model.parse_retry_after(None) is None
    assert model.parse_retry_after("not-a-date") is None


def test_parse_rate_limit_headers_remaining_and_reset(model):
    headers = {
        "Retry-After": "7",
        "x-ratelimit-remaining-requests": "0",
        "x-ratelimit-reset-requests": "30",
        "x-ratelimit-remaining-tokens": "5",
        "x-ratelimit-reset-tokens": "50",
    }
    info = model.parse_rate_limit_headers(headers)
    assert info["retry_after"] == 7
    assert info["remaining"] == 0
    assert info["reset_in"] == 30
    # remaining=0 with only a reset header should fill retry_after
    info = model.parse_rate_limit_headers({
        "x-ratelimit-remaining-requests": "0",
        "x-ratelimit-reset-requests": "15",
    })
    assert info["remaining"] == 0 and info["retry_after"] == 15


def test_exp_backoff_jitter_and_cap(model):
    assert model.exp_backoff_sec(1, jitter=False) == 120
    assert model.exp_backoff_sec(2, jitter=False) == 240
    assert model.exp_backoff_sec(3, jitter=False) == 480
    assert model.exp_backoff_sec(8, jitter=False) == 3600
    class R:
        def random(self): return 0.0  # 0.75x
    v = model.exp_backoff_sec(1, jitter=True, rng=R())
    assert 89 <= v <= 91


def test_bench_after_three_429s(model, tmp_path, monkeypatch):
    monkeypatch.setattr(model, "USAGE_PATH", tmp_path / "u.json")
    rec = None
    for _ in range(3):
        rec = model.record_attempt("groq", retry_after=None, backoff=True, is_429=True, jitter=False)
    assert rec["benched"] is True
    assert rec["rl_streak"] == 3
    # Benched until daily reset or 6h, not the 2-minute step.
    assert rec["backoff_until"] - time.time() > 300
    # Success clears the bench.
    rec = model.record_attempt("groq", backoff=False)
    assert rec["benched"] is False and rec["rl_streak"] == 0 and rec["backoff_until"] == 0


def test_pace_respects_min_interval(model, tmp_path, monkeypatch):
    monkeypatch.setattr(model, "USAGE_PATH", tmp_path / "u.json")
    slept = []
    monkeypatch.setattr(model.time, "sleep", lambda s: slept.append(s))
    model.pace("speka", {"speka_min_interval_sec": "5"})
    # Second call should request a wait close to 5s (clock may move a little).
    model.pace("speka", {"speka_min_interval_sec": "5"})
    assert slept and 3 <= slept[0] <= 5.5


def test_is_backoff_http(model):
    assert model.is_backoff_http(429, "")
    assert model.is_backoff_http(503, "overload")
    assert model.is_backoff_http(403, "quota exceeded")
    assert model.is_backoff_http(403, "otp_required")
    assert not model.is_backoff_http(403, "invalid api key signature")
    assert not model.is_backoff_http(400, "bad request")
