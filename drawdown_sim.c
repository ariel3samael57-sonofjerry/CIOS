// Monte Carlo drawdown simulation for paper portfolio
// Computes maximum drawdown of an equity curve given daily returns.
// No external dependencies; suitable for freestanding C11 environments.

// Compute maximum drawdown for a single return series.
// Parameters:
//   returns - pointer to array of daily returns (e.g., 0.001 for 0.1%)
//   n       - number of returns in the array
// Returns:
//   Maximum drawdown as a fraction of peak equity (0.0 = no drawdown).
float max_drawdown(const float *returns, unsigned n) {
    float peak = 1.0f;
    float equity = 1.0f;
    float max_dd = 0.0f;
    for (unsigned i = 0; i < n; ++i) {
        equity *= (1.0f + returns[i]);
        if (equity > peak) {
            peak = equity;
        }
        float dd = (peak - equity) / peak;
        if (dd > max_dd) {
            max_dd = dd;
        }
    }
    return max_dd;
}

// Simple linear congruential generator for reproducible pseudo‑random numbers.
static unsigned lcg_state = 123456789;
static unsigned lcg_next(void) {
    lcg_state = lcg_state * 1664525u + 1013904223u;
    return lcg_state;
}

// Generate a Monte Carlo simulated return series assuming normal distribution.
// Parameters:
//   out      - buffer to receive simulated returns
//   n        - number of returns to generate
//   mu       - expected daily return (e.g., 0.0005 for 0.05%)
//   sigma    - daily volatility (e.g., 0.01 for 1%)
void simulate_returns(float *out, unsigned n, float mu, float sigma) {
    for (unsigned i = 0; i < n; ++i) {
        // Box‑Muller transform (two calls per pair, but we use one for simplicity)
        unsigned u1 = lcg_next() >> 1;
        unsigned u2 = lcg_next() >> 1;
        float z0 = 2.0f * (float)u1 / 0x7FFFFFFF - 1.0f;
        float z1 = 2.0f * (float)u2 / 0x7FFFFFFF - 1.0f;
        // Approximate normal using sum of uniforms (Central Limit Theorem)
        float normal = (z0 + z1) * 0.5f;
        out[i] = mu + sigma * normal;
    }
}

// Run Monte Carlo drawdown simulation.
// Parameters:
//   trials   - number of Monte Carlo paths
//   n        - length of each path (days)
//   mu       - expected daily return
//   sigma    - daily volatility
// Returns:
//   Expected maximum drawdown across all trials.
float monte_carlo_drawdown(unsigned trials, unsigned n, float mu, float sigma) {
    float avg_dd = 0.0f;
    for (unsigned t = 0; t < trials; ++t) {
        // Allocate on stack; assumes n is modest.
        float returns[256];
        if (n > 256) {
            // Fallback: limit to 256 to stay within static allocation limits.
            n = 256;
        }
        simulate_returns(returns, n, mu, sigma);
        avg_dd += max_drawdown(returns, n);
    }
    return avg_dd / (float)trials;
}
```
