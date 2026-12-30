import math
import random


def compute_metrics(trades):
    if not trades:
        return {
            "profit_factor": 0.0,
            "expectancy": 0.0,
            "trade_count": 0,
            "max_drawdown": 0.0,
        }

    gross_profit = sum(t for t in trades if t > 0)
    gross_loss = abs(sum(t for t in trades if t < 0))
    total = sum(trades)

    if gross_loss == 0:
        profit_factor = float("inf") if gross_profit > 0 else 0.0
    else:
        profit_factor = gross_profit / gross_loss

    expectancy = total / len(trades)

    peak = 0.0
    max_dd = 0.0
    equity = 0.0
    for t in trades:
        equity += t
        if equity > peak:
            peak = equity
        dd = peak - equity
        if dd > max_dd:
            max_dd = dd

    return {
        "profit_factor": profit_factor,
        "expectancy": expectancy,
        "trade_count": len(trades),
        "max_drawdown": max_dd,
    }


def evaluate_gate(metrics):
    pf = metrics["profit_factor"]
    count = metrics["trade_count"]
    exp = metrics["expectancy"]

    if count < 100:
        return "PARK", "insufficient_trades"
    if pf < 1.3:
        return "PARK", "profit_factor_below_gate"
    if exp <= 0:
        return "PARK", "non_positive_expectancy"

    return "CANDIDATE", "gate_passed"


def walk_forward_report(trades):
    metrics = compute_metrics(trades)
    verdict, reason = evaluate_gate(metrics)
    return {
        "metrics": metrics,
        "verdict": verdict,
        "reason": reason,
        "executed": False,
    }


def _self_test():
    rng = random.Random(42)

    # Passing series: 120 trades, high win rate, positive expectancy
    passing_trades = []
    for _ in range(120):
        if rng.random() < 0.6:
            passing_trades.append(rng.uniform(10, 50))
        else:
            passing_trades.append(-rng.uniform(5, 20))

    res_pass = walk_forward_report(passing_trades)
    assert res_pass["verdict"] == "CANDIDATE", f"Expected CANDIDATE, got {res_pass['verdict']}"
    assert res_pass["executed"] is False
    assert res_pass["metrics"]["trade_count"] == 120
    assert res_pass["metrics"]["profit_factor"] >= 1.3
    assert res_pass["metrics"]["expectancy"] > 0

    # Failing series: 50 trades (below 100)
    failing_trades = [rng.uniform(-10, 10) for _ in range(50)]
    res_fail = walk_forward_report(failing_trades)
    assert res_fail["verdict"] == "PARK", f"Expected PARK, got {res_fail['verdict']}"
    assert res_fail["reason"] == "insufficient_trades"
    assert res_fail["executed"] is False

    # Failing series: 150 trades but low profit factor
    low_pf_trades = []
    for _ in range(150):
        if rng.random() < 0.4:
            low_pf_trades.append(rng.uniform(5, 15))
        else:
            low_pf_trades.append(-rng.uniform(10, 30))

    res_low_pf = walk_forward_report(low_pf_trades)
    assert res_low_pf["verdict"] == "PARK", f"Expected PARK, got {res_low_pf['verdict']}"
    assert res_low_pf["reason"] == "profit_factor_below_gate"
    assert res_low_pf["executed"] is False

    # Empty series
    res_empty = walk_forward_report([])
    assert res_empty["verdict"] == "PARK"
    assert res_empty["reason"] == "insufficient_trades"
    assert res_empty["executed"] is False

    print("PASS: self-test completed successfully")
    print(f"  Passing series: PF={res_pass['metrics']['profit_factor']:.4f}, "
          f"Exp={res_pass['metrics']['expectancy']:.4f}, "
          f"Count={res_pass['metrics']['trade_count']}, "
          f"MaxDD={res_pass['metrics']['max_drawdown']:.4f}")
    print(f"  Failing series (low count): Verdict={res_fail['verdict']}, Reason={res_fail['reason']}")
    print(f"  Failing series (low PF): Verdict={res_low_pf['verdict']}, Reason={res_low_pf['reason']}")
    print(f"  All executed=False: {all(r['executed'] is False for r in [res_pass, res_fail, res_low_pf, res_empty])}")


if __name__ == "__main__":
    _self_test()
