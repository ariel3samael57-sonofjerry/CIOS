/* Fat-tail stress test for risk module */
/* This test generates extreme loss values following a Pareto distribution
 * and verifies that the risk calculation does not overflow and returns
 * a finite value. */

#include "risk.h"

/* Simple pseudo‑random generator for reproducibility */
static unsigned long xorshift64star(void) {
    static unsigned long x = 88172645463325252ULL;
    x ^= x >> 12;
    x ^= x << 25;
    x ^= x >> 27;
    return x * 2685821657736338717ULL;
}

int main(void) {
    /* Generate 10000 loss samples with heavy tail */
    double losses[10000];
    for (int i = 0; i < 10000; ++i) {
        double u = (xorshift64star() >> 11) * (1.0 / (1ULL << 53));
        /* Pareto with shape alpha=1.5, scale xm=1 */
        losses[i] = 1.0 / (pow(u, 1.0/1.5));
    }
    /* Compute risk metric, e.g., Value‑at‑Risk at 99% */
    double var = risk_value_at_risk(losses, 10000, 0.99);
    /* Ensure result is finite and positive */
    if (!(var > 0.0 && var < 1e12)) {
        return 1; /* fail */
    }
    return 0; /* success */
}
