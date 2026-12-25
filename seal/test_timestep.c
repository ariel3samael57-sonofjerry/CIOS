#include <stdio.h>
#include <math.h>

#define EXPECT_NEAR(a, b, eps) \
    do { \
        double _a = (a), _b = (b); \
        if (fabs(_a - _b) > (eps)) { \
            fprintf(stderr, "FAIL: %s:%d expected %f, got %f\n", __FILE__, __LINE__, _b, _a); \
            return 1; \
        } \
    } while (0)

static double simulate_step(double dt, double steps) {
    double t = 0.0;
    for (int i = 0; i < steps; i++) {
        t += dt;
    }
    return t;
}

int main(void) {
    double dt = 0.1;
    int steps = 10;
    double expected = 1.0;
    double tolerance = 1e-15;

    double result = simulate_step(dt, steps);
    EXPECT_NEAR(result, expected, tolerance);

    dt = 0.01;
    steps = 100;
    expected = 1.0;
    result = simulate_step(dt, steps);
    EXPECT_NEAR(result, expected, tolerance);

    dt = 1.0 / 3.0;
    steps = 3;
    expected = 1.0;
    result = simulate_step(dt, steps);
    EXPECT_NEAR(result, expected, 1e-15);

    printf("PASS: timestep accuracy tests\n");
    return 0;
}
