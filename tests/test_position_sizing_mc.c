#include <stdio.h>
#include <stdlib.h>
#include <math.h>

static int mc_simulate(double initial_cap, double max_drawdown, int steps) {
    double cap = initial_cap;
    double peak = initial_cap;
    for (int i = 0; i < steps; i++) {
        double ret = (rand() / (double)RAND_MAX - 0.5) * 0.02;
        cap *= (1.0 + ret);
        if (cap > peak) peak = cap;
        double dd = (peak - cap) / peak;
        if (dd > max_drawdown) return 0;
    }
    return 1;
}

int main(void) {
    srand(42);
    int trials = 1000;
    int successes = 0;
    for (int i = 0; i < trials; i++) {
        if (mc_simulate(10000.0, 0.20, 100)) successes++;
    }
    double success_rate = (double)successes / trials;
    if (success_rate < 0.5) {
        fprintf(stderr, "FAIL: success rate %.2f below threshold 0.5\n", success_rate);
        return 1;
    }
    printf("PASS: success rate %.2f\n", success_rate);
    return 0;
}
