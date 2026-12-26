import json, os, sys
sys.path.insert(0, "/root/cios/queue")
os.environ["CIOS_GH_CHECK_LOG"] = "/tmp/gh-check-test.jsonl"
os.environ["CIOS_GH_LIMIT_STATE"] = "/tmp/gh-limit-test.json"
import gh_fallback as g
g.LOG_PATH = g.Path("/tmp/gh-check-test.jsonl"); g.LIMIT_STATE = g.Path("/tmp/gh-limit-test.json")
for p in (g.LOG_PATH, g.LIMIT_STATE):
    p.unlink(missing_ok=True)

# 1. GraphQL secondary limit -> REST serves, logged
code, payload, serving = g.graphql_or_rest(
    lambda: (403, {"message": "You have exceeded a secondary rate limit"}, {"retry-after": "30"}),
    lambda: (200, {"check_runs": [{"name": "ci", "conclusion": "success"}]}),
    "/commits/abc/check-runs")
assert (code, serving) == (200, "rest"), (code, serving)
assert payload["check_runs"][0]["conclusion"] == "success"

# 2. GraphQL ok -> stays graphql
code, _, serving = g.graphql_or_rest(lambda: (200, {"ok": 1}), lambda: (500, {}), "/pulls/1")
assert (code, serving) == (200, "graphql")

# 3. Both limited -> backoff surfaced, no retry
calls = []
def rest_limited():
    calls.append(1); return (429, {"message": "secondary rate limit"}, {"retry-after": "45"})
code, _, serving = g.graphql_or_rest(
    lambda: (429, {"message": "secondary rate limit"}, {}), rest_limited, "/pulls/2")
assert serving == "rest-limited" and len(calls) == 1

# 4. Non-limit 403 (permissions) does not fall back
code, _, serving = g.graphql_or_rest(lambda: (403, {"message": "Forbidden"}), lambda: (200, {}), "/pulls/3")
assert (code, serving) == (403, "graphql")

lines = [json.loads(l) for l in g.LOG_PATH.read_text().splitlines()]
assert [l["serving"] for l in lines] == ["graphql", "rest", "graphql", "graphql", "rest", "graphql"], lines
print("test_gh_fallback: all passed,", len(lines), "log lines")
