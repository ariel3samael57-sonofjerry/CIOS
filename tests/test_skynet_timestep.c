#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#define TOLERANCE 1e-9

static int test_timestep_accuracy(void) {
    double dt = 0.01;
    double t = 0.0;
    int steps = 1000;
    double expected_t = 10.0;

    for (int i = 0; i < steps; i++) {
        t += dt;
    }

    if (fabs(t - expected_t) > TOLERANCE) {
        fprintf(stderr, "FAIL: timestep accumulation error. expected %.9f, got %.9f\n", expected_t, t);
        return 1;
    }

    double dt2 = 0.1;
    double t2 = 0.0;
    int steps2 = 10;
    double expected_t2 = 1.0;

    for (int i = 0; i < steps2; i++) {
        t2 += dt2;
    }

    if (fabs(t2 - expected_t2) > TOLERANCE) {
        fprintf(stderr, "FAIL: timestep accumulation error (0.1). expected %.9f, got %.9f\n", expected_t2, t2);
        return 1;
    }

    printf("PASS: timestep accuracy\n");
    return 0;
}

int main(void) {
    int rc = test_timestep_accuracy();
    return rc;
}
