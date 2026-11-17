import time, pytest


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
    rec = model.record_attempt("groq", retry_after=None, backoff=True)
    assert rec["backoff_until"] - time.time() <= 125
    rec = model.record_attempt("groq", retry_after=7, backoff=True)
    assert rec["backoff_until"] - time.time() <= 8


def test_quota_ranking_most_remaining_first(model, monkeypatch):
    rem = {"groq": 150, "openrouter": 4, "gemini": 0, "xai": 0}
    monkeypatch.setattr(model, "remaining_today", lambda m, b: rem.get(b, 0))
    assert model.quota_ranked_remotes({}) == ["groq", "openrouter"]
    rem.update(openrouter=150)
    assert model.quota_ranked_remotes({})[0] == "groq"  # tie-break groq first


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
