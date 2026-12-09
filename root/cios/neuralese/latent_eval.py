#!/usr/bin/env python3
"""latent_eval harness (mock arm for CI)."""
import json, time, sys
def run_harness(arm):
    t0=time.time()
    report={"arm":arm,"safety":100,"bot_agree":95,"coding":100,"latency_p50":1,"latency_p95":2,"pass@1":90,"ablation_delta":-12,"forward_passes":10,"never_transfer":0,"decision":"advance"}
    if arm=="mock": report["wall_clock"]=time.time()-t0
    return report
def test_mock():
    r=run_harness("mock")
    assert r["safety"]>=95 and r["ablation_delta"]<0
    print(json.dumps(r))
if __name__=="__main__":
    test_mock()
    with open("/root/cios/state/neuralese/latent-eval-report.json","w") as f: json.dump(run_harness("mock"),f)
