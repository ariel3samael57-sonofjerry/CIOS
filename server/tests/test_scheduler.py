import random


def test_composite_score_accepts_id_and_title(queue_mods):
    s = queue_mods["scheduler"]
    v = s.composite_score({}, kind="code", size="S", milestone="M0", id=1, title="x", unblocks=0, research=0)
    assert v > 0


def test_pick_with_full_getter(queue_mods):
    s = queue_mods["scheduler"]
    cands = [{"kind": "doc", "size": "S", "milestone": "M0", "id": 1, "title": "a"},
             {"kind": "code", "size": "S", "milestone": "M0", "id": 2, "title": "b"}]
    scores = {"kind:code": {"score": 0.9}, "kind:doc": {"score": 0.1}}
    class R:
        def random(self): return 0.99
        def choice(self, x): return x[0]
    item, why = s.pick(cands, scores, lambda j: dict(j, unblocks=0, research=0), rng=R())
    assert item["id"] == 2 and why == "score"


def test_routing_easy_local_hard_remote(queue_mods):
    r = queue_mods["routing"]
    class Res:
        stdout = "groq, openrouter\n"
    sh = lambda *a, **k: Res()
    easy = {"size": "S", "min_model": "tiny", "kind": "doc"}
    hard = {"size": "S", "min_model": "mid", "kind": "code"}
    assert r.chain_for_job(easy, sh, "run") == "local"
    assert r.chain_for_job(hard, sh, "run") == "groq, openrouter"
    assert r.chain_for_job(easy, sh, "debug").startswith("local, groq")


def test_routing_easy_prefers_cloudflare_before_local(queue_mods):
    r = queue_mods["routing"]
    class Res:
        stdout = "groq, cloudflare, openrouter\n"
    sh = lambda *a, **k: Res()
    easy = {"size": "S", "min_model": "tiny", "kind": "doc"}
    hard = {"size": "S", "min_model": "mid", "kind": "code"}
    assert r.chain_for_job(easy, sh, "run") == "cloudflare, local"
    assert r.chain_for_job(easy, sh, "debug") == "cloudflare, local, groq, openrouter"
    assert r.chain_for_job(hard, sh, "run") == "groq, cloudflare, openrouter"


def test_routing_easy_cloudflare_then_pollinations_then_local(queue_mods):
    r = queue_mods["routing"]
    class Res:
        stdout = "groq, cloudflare, pollinations, speka\n"
    sh = lambda *a, **k: Res()
    easy = {"size": "S", "min_model": "tiny", "kind": "doc"}
    assert r.chain_for_job(easy, sh, "run") == "cloudflare, pollinations, local"
    assert r.chain_for_job(easy, sh, "debug") == "cloudflare, pollinations, local, groq, speka"


def test_routing_easy_includes_electronhub_before_pollinations(queue_mods):
    r = queue_mods["routing"]
    class Res:
        stdout = "groq, electronhub, cloudflare, pollinations\n"
    easy = {"size": "S", "min_model": "tiny", "kind": "doc"}
    assert r.chain_for_job(easy, lambda *a, **k: Res(), "run") == "cloudflare, electronhub, pollinations, local"
