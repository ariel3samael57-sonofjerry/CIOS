"""Job #3829: adaptive step-size ODE solver example (examples/ode_adaptive.sky).

The example runs through the CLI. Its output is checked bit-for-bit against
a Python transcription of the same arithmetic, and against the physics:
the global error tracks the tolerance, a tighter tolerance takes more
steps, a too-large first step is rejected, and a polynomial RK4 integrates
exactly is solved in a few steps with no rejections.
"""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "ode_adaptive.sky"
TAU = 6.283185307179586


def _axpy(a, x, y):
    return [a * xi + yi for xi, yi in zip(x, y, strict=True)]


def rk4(f, t, s, dt):
    k1 = f(t, s)
    k2 = f(t + dt / 2.0, _axpy(dt / 2.0, k1, s))
    k3 = f(t + dt / 2.0, _axpy(dt / 2.0, k2, s))
    k4 = f(t + dt, _axpy(dt, k3, s))
    return [s[i] + dt / 6.0 * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) for i in range(len(s))]


def adaptive(f, s0, t_end, h0, tol):
    t, s, h, accepted, rejected = 0.0, s0, h0, 0, 0
    while t < t_end:
        last = t + h >= t_end
        if last:
            h = t_end - t
        full = rk4(f, t, s, h)
        half = rk4(f, t, s, h / 2.0)
        two = rk4(f, t + h / 2.0, half, h / 2.0)
        err = max(abs(a - b) for a, b in zip(full, two, strict=True)) / 15.0
        if err <= tol:
            s = [two[i] + (two[i] - full[i]) / 15.0 for i in range(len(two))]
            t = t_end if last else t + h
            accepted += 1
            if err < tol / 32.0:
                h = h * 2.0
        else:
            rejected += 1
            h = h / 2.0
    return s, accepted, rejected


def oscillator(_t, s):
    return [s[1], -s[0]]


def fast_decay(_t, s):
    return [-50.0 * s[0]]


def ramp(t, _s):
    return [t]


def expected_output() -> str:
    lines = []
    for tol in (0.000001, 0.00000000001):
        s, acc, rej = adaptive(oscillator, [1.0, 0.0], TAU, 0.5, tol)
        lines.append(f"osc {tol!r} {s[0]!r} {s[1]!r} {acc} {rej}")
    s, acc, rej = adaptive(fast_decay, [1.0], 1.0, 0.5, 0.000000001)
    lines.append(f"fast {s[0]!r} {acc} {rej}")
    s, acc, rej = adaptive(ramp, [0.0], 4.0, 0.25, 0.000000001)
    lines.append(f"ramp {s[0]!r} {acc} {rej}")
    return "\n".join(lines) + "\n"


def run_example() -> str:
    result = subprocess.run(  # noqa: S603, RUF100 - fixed argv, test-owned paths
        [sys.executable, "-m", "skynet", str(EXAMPLE)],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    return result.stdout


def parsed():
    rows = [line.split() for line in run_example().splitlines()]
    osc = {float(r[1]): (float(r[2]), float(r[3]), int(r[4]), int(r[5])) for r in rows if r[0] == "osc"}
    fast = next(r for r in rows if r[0] == "fast")
    ramp_row = next(r for r in rows if r[0] == "ramp")
    return osc, (float(fast[1]), int(fast[2]), int(fast[3])), (float(ramp_row[1]), int(ramp_row[2]), int(ramp_row[3]))


def test_output_matches_python_reference_exactly():
    assert run_example() == expected_output()


def test_oscillator_error_tracks_tolerance_and_steps_grow():
    osc, _fast, _ramp = parsed()
    loose, tight = osc[0.000001], osc[0.00000000001]
    err_loose = math.hypot(loose[0] - 1.0, loose[1])
    err_tight = math.hypot(tight[0] - 1.0, tight[1])
    assert err_loose < 10 * 0.000001
    assert err_tight < 10 * 0.00000000001
    assert err_tight < err_loose / 1e4
    assert tight[2] > 5 * loose[2]  # accepted steps: tighter tolerance costs more


def test_oversized_first_step_is_rejected():
    _osc, (y, accepted, rejected), _ramp = parsed()
    assert rejected >= 1                       # h = 0.5 is far too large for k = 50
    assert accepted > rejected
    assert abs(y - math.exp(-50.0)) < 1e-9     # absolute tolerance given


def test_polynomial_is_exact_in_few_steps_without_rejections():
    _osc, _fast, (y, accepted, rejected) = parsed()
    assert y == 8.0                            # t^2 / 2 at t = 4
    assert rejected == 0
    assert accepted <= 6                       # step doubles: 0.25, 0.5, 1, 2, then clipped
