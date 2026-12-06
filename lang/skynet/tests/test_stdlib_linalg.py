"""Tests for the Skynet linalg stdlib module (skynet.stdlib_linalg), job #2538."""

from __future__ import annotations

import pytest

from skynet.errors import SkynetError
from skynet.evaluator import run_source


def printed(source: str) -> str:
    _value, output = run_source(source, filename="<test>")
    return output


def failure(source: str) -> SkynetError:
    with pytest.raises(SkynetError) as caught:
        run_source(source, filename="<test>")
    return caught.value


def test_solve_2x2():
    out = printed('import "linalg";\nlet x = unwrap(linalg.solve([[2.0, 1.0], [1.0, 3.0]], [3.0, 5.0]));\n'
                  'print(x[0]);\nprint(x[1]);')
    a, b = (float(v) for v in out.split())
    assert a == pytest.approx(0.8) and b == pytest.approx(1.4)


def test_solve_needs_pivoting_and_accepts_ints():
    # a[0][0] == 0: fails without partial pivoting.
    src = ('import "linalg";\nlet a = [[0, 2, 1], [1, 1, 1], [2, 1, 0]];\nlet b = [5, 4, 4];\n'
           'let x = unwrap(linalg.solve(a, b));\nprint(x);\nprint(linalg.residual(a, x, b) < 0.000000001);')
    lines = printed(src).splitlines()
    assert lines[1] == "true"
    xs = [float(v) for v in lines[0].strip("[]").split(",")]
    assert xs == pytest.approx([1.0, 2.0, 1.0])


def test_singular_is_err_not_crash():
    out = printed('import "linalg";\nlet r = linalg.solve([[1.0, 2.0], [2.0, 4.0]], [1.0, 2.0]);\n'
                  'print(is_ok(r));\nprint(unwrap_err(r));')
    assert out == "false\nsingular matrix\n"
    out = printed('import "linalg";\nprint(is_ok(linalg.inv([[1, 2], [2, 4]])));')
    assert out == "false\n"


def test_near_singular_scale_invariant():
    # Same matrix scaled by 1e-9 is still well-conditioned and must solve.
    out = printed('import "linalg";\nlet r = linalg.solve([[0.000000002, 0.000000001], '
                  '[0.000000001, 0.000000003]], [0.000000003, 0.000000005]);\nprint(is_ok(r));')
    assert out == "true\n"


def test_det_and_inv():
    out = printed('import "linalg";\nprint(linalg.det([[4, 3], [6, 3]]));\n'
                  'print(linalg.det([[1, 2], [2, 4]]));\nprint(linalg.det([[0, 1], [1, 0]]));')
    vals = [float(v) for v in out.split()]
    assert vals == pytest.approx([-6.0, 0.0, -1.0])
    out = printed('import "linalg";\nlet a = [[4.0, 7.0], [2.0, 6.0]];\n'
                  'let ai = unwrap(linalg.inv(a));\nlet i = linalg.matmul(a, ai);\n'
                  'print(i[0][0]);\nprint(i[0][1]);\nprint(i[1][0]);\nprint(i[1][1]);')
    vals = [float(v) for v in out.split()]
    assert vals == pytest.approx([1.0, 0.0, 0.0, 1.0], abs=1e-12)


def test_matvec_matmul_transpose():
    out = printed('import "linalg";\nprint(linalg.matvec([[1, 2], [3, 4], [5, 6]], [1, 1]));\n'
                  'print(linalg.matmul([[1, 2, 3]], [[1], [2], [3]]));\n'
                  'print(linalg.transpose([[1, 2, 3], [4, 5, 6]]));')
    assert out.splitlines() == ["[3.0, 7.0, 11.0]", "[[14.0]]", "[[1.0, 4.0], [2.0, 5.0], [3.0, 6.0]]"]


def test_larger_system_residual():
    # 6x6 diagonally dominant system built in Skynet itself.
    src = ('import "linalg";\nlet mut a = [];\nlet mut b = [];\n'
           'for i in range(6) {\n  let mut row = [];\n  for j in range(6) {\n'
           '    if i == j { push(row, 10.0); } else { push(row, float(i + j) / 10.0); }\n  }\n'
           '  push(a, row);\n  push(b, float(i + 1));\n}\n'
           'let x = unwrap(linalg.solve(a, b));\nprint(linalg.residual(a, x, b) < 0.000000001);')
    assert printed(src) == "true\n"


@pytest.mark.parametrize("call,msg", [
    ('linalg.solve([[1, 2], [3, 4]], [1])', "vector has 1 entries"),
    ('linalg.solve([[1, 2, 3], [4, 5, 6]], [1, 2])', "square matrix"),
    ('linalg.det([[1, 2], [3]])', "equal length"),
    ('linalg.matvec([[1, 2]], ["a", 1])', "expected numbers, got str"),
    ('linalg.matmul([[1, 2]], [[1, 2]])', "do not align"),
    ('linalg.det([])', "non-empty"),
    ('linalg.solve([[true]], [1])', "expected numbers, got bool"),
    ('linalg.inv([[1]], 2)', "expected 1 argument"),
])
def test_shape_and_type_errors_raise(call, msg):
    err = failure(f'import "linalg";\nlet r = {call};')
    assert msg in str(err)


def test_static_backend_rejects_linalg():
    from skynet.checker import _STDLIB_MODULES
    assert "linalg" in _STDLIB_MODULES
