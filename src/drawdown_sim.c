/* drawdown_sim.c - Monte Carlo simulation harness for max drawdown analysis
 *
 * This file implements a lightweight, freestanding Monte‑Carlo engine that
 * generates a configurable number of price paths and computes the average
 * maximum drawdown across those paths.  It uses only C11 language features,
 * no libc calls, and a simple xorshift64* PRNG.
 *
 * The public API consists of a single function:
 *
 *   void simulate_drawdown(uint64_t seed,
 *                          uint32_t paths,
 *                          uint32_t steps,
 *                          double *out_avg_max_dd);
 *
 * Parameters
 *   seed            – initial PRNG seed (must be non‑zero)
 *   paths           – number of Monte‑Carlo paths to simulate
 *   steps           – number of time steps per path
 *   out_avg_max_dd  – pointer to a double that receives the average max drawdown
 *
 * The function is deterministic given the same seed and parameters and is
 * safe for inclusion in the CIOS kernel (no dynamic allocation, no I/O).
 */

#include <stdint.h>

/* Simple xorshift64* PRNG – returns a 64‑bit random value */
static uint64_t xorshift64star(uint64_t *state)
{
    uint64_t x = *state;
    x ^= x >> 12;
    x ^= x << 25;
    x ^= x >> 27;
    *state = x;
    return x * UINT64_C(0x2545F4914F6CDD1D);
}

/* Convert a 64‑bit random integer to a double in [0,1) */
static double rand_double(uint64_t *state)
{
    /* Divide by 2^64 as a double; the denominator is exactly representable */
    return (double)xorshift64star(state) / (double)UINT64_MAX;
}

/* Simulate price paths and compute average maximum drawdown */
void simulate_drawdown(uint64_t seed,
                       uint32_t paths,
                       uint32_t steps,
                       double *out_avg_max_dd)
{
    if (seed == 0 || out_avg_max_dd == (void *)0) {
        return;
    }

    double total_max_dd = 0.0;
    uint64_t prng_state = seed;

    for (uint32_t p = 0; p < paths; ++p) {
        double price = 1.0;      /* start price */
        double peak  = 1.0;
        double max_dd = 0.0;

        for (uint32_t s = 0; s < steps; ++s) {
            /* Simple random walk: +/- 1% per step */
            double u = rand_double(&prng_state);          /* [0,1) */
            double change = (u - 0.5) * 0.02;              /* [-0.01, +0.01] */
            price *= (1.0 + change);\n+            if (price > peak) {\n+                peak = price;\n+            } else {\n+                double dd = (peak - price) / peak;\n+                if (dd > max_dd) {\n+                    max_dd = dd;\n+                }\n+            }\n+        }\n+\n+        total_max_dd += max_dd;\n+    }\n+\n+    *out_avg_max_dd = total_max_dd / (double)paths;\n+}\n+\n*** End of File ***
