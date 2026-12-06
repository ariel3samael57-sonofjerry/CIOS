"""Job #2583: simulation stepper harness example (examples/sim_stepper.sky).

The example is run through the CLI. Its output is checked bit-for-bit
against a Python transcription of the same arithmetic, and against the
physics: RK4 conserves oscillator energy far better than Euler, and the
global error shrinks with the expected order when dt is halved.
"""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "sim_stepper.sky"
TAU = 6.283185307179586


def _axpy(a, x, y):
    return [a * xi + yi for xi, yi in zip(x, y, strict=True)]


def euler(f, t, s, dt):
    return _axpy(dt, f(t, s), s)


def midpoint(f, t, s, dt):
    k1 = f(t, s)
    k2 = f(t + dt / 2.0, _axpy(dt / 2.0, k1, s))
    return _axpy(dt, k2, s)


def rk4(f, t, s, dt):
    k1 = f(t, s)
    k2 = f(t + dt / 2.0, _axpy(dt / 2.0, k1, s))
    k3 = f(t + dt / 2.0, _axpy(dt / 2.0, k2, s))
    k4 = f(t + dt, _axpy(dt, k3, s))
    return [s[i] + dt / 6.0 * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) for i in range(len(s))]


def simulate(stepper, f, s0, t0, dt, n):
    s = s0
    for i in range(n):
        s = stepper(f, t0 + float(i) * dt, s, dt)
    return s


def oscillator(_t, s):
    return [s[1], -s[0]]


def decay(_t, s):
    return [-0.5 * s[0]]


def energy(s):
    return (s[0] * s[0] + s[1] * s[1]) / 2.0


def expected_output() -> str:
    lines = []
    for name, st in (("euler", euler), ("midpoint", midpoint), ("rk4", rk4)):
        for n in (100, 200):
            s = simulate(st, oscillator, [1.0, 0.0], 0.0, TAU / float(n), n)
            lines.append(f"osc {name} {n} {s[0]!r} {s[1]!r} {energy(s)!r}")
        y = simulate(st, decay, [1.0], 0.0, 0.1, 40)
        lines.append(f"decay {name} {y[0]!r}")
    return "\n".join(lines) + "\n"


def run_example() -> str:
    result = subprocess.run(
        [sys.executable, "-m", "skynet", str(EXAMPLE)],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    return result.stdout


def parse(out: str):
    osc, dec = {}, {}
    for line in out.splitlines():
        parts = line.split()
        if parts[0] == "osc":
            osc[(parts[1], int(parts[2]))] = tuple(float(x) for x in parts[3:])
        else:
            dec[parts[1]] = float(parts[2])
    return osc, dec


def test_output_matches_python_reference_exactly():
    assert run_example() == expected_output()


def test_physics_properties():
    osc, dec = parse(run_example())
    # One full period returns near the start; error vs exact [1, 0].
    err = {k: math.hypot(v[0] - 1.0, v[1]) for k, v in osc.items()}
    assert err[("rk4", 100)] < 1e-6
    assert err[("euler", 100)] > 0.1
    # Euler gains energy on the oscillator; RK4 drifts only ~4e-8 per period.
    assert osc[("euler", 100)][2] > 0.6
    assert abs(osc[("rk4", 100)][2] - 0.5) < 1e-6
    # Order of accuracy from halving dt: Euler ~1, midpoint ~2, RK4 ~4.
    for name, order in (("euler", 1), ("midpoint", 2), ("rk4", 4)):
        ratio = err[(name, 100)] / err[(name, 200)]
        assert 2 ** order * 0.7 < ratio < 2 ** order * 1.4, (name, ratio)
    exact = math.exp(-0.5 * 4.0)
    assert abs(dec["rk4"] - exact) < 1e-7
    assert abs(dec["euler"] - exact) > abs(dec["midpoint"] - exact) > abs(dec["rk4"] - exact)
