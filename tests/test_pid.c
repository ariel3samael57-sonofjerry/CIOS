#include "src/seal/pid.h"
#include <assert.h>
#include <math.h>

static int approx_eq(double a, double b, double eps) {
    return fabs(a - b) < eps;
}

int main(void) {
    pid_t p;
    pid_init(&p, 1.0, 0.1, 0.01);

    /* Test 1: P-only response */
    double out = pid_update(&p, 10.0, 0.1);
    assert(approx_eq(out, 10.0 + 0.1 * 10.0 * 0.1 + 0.01 * (10.0 - 0.0) / 0.1, 1e-9));

    /* Test 2: Reset clears state */
    pid_reset(&p);
    assert(p.integral == 0.0);
    assert(p.prev_error == 0.0);

    /* Test 3: Invalid dt returns 0 */
    double bad = pid_update(&p, 5.0, 0.0);
    assert(bad == 0.0);

    /* Test 4: Integral accumulation */
    pid_init(&p, 0.0, 1.0, 0.0);
    pid_update(&p, 1.0, 1.0);
    assert(approx_eq(p.integral, 1.0, 1e-9));
    pid_update(&p, 1.0, 1.0);
    assert(approx_eq(p.integral, 2.0, 1e-9));

    /* Test 5: Anti-windup clamp */
    pid_init(&p, 0.0, 1.0, 0.0);
    for (int i = 0; i < 200; i++) {
        pid_update(&p, 1.0, 1.0);
    }
    assert(p.integral <= 100.0);

    return 0;
}
