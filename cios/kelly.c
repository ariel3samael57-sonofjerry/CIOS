#include <stdint.h>

/* paper-only Kelly + fractional Kelly blend */
double cios_kelly_blend(double win_prob, double odds_b, double frac) {
    if (win_prob <= 0.0 || win_prob >= 1.0 || odds_b <= 0.0 || frac <= 0.0 || frac > 1.0)
        return 0.0;
    double f_full = win_prob - (1.0 - win_prob) / odds_b;
    if (f_full <= 0.0)
        return 0.0;
    double f = f_full * frac;
    if (f > 0.25) f = 0.25; /* conservative cap for paper */
    return f;
}
#include <stdint.h>

/*
 * Kelly Criterion Calculator
 *
 * Computes optimal bet size as a fraction of bankroll.
 * Formula: f = (bp - q) / b
 *   b = net odds in favor of the bet (payoff ratio - 1)
 *   p = probability of winning
 *   q = probability of losing (1 - p)
 *
 * Returns 0 if p <= 0, p >= 1, or b <= 0.
 * Returns 0 if calculated f < 0 (negative edge).
 * Returns f * 1000000 (scaled integer) to avoid floating point.
 */

int64_t cios_kelly(int64_t win_rate_bps, int64_t payoff_ratio_bps) {
    /* win_rate_bps: win rate in basis points (0-10000) */
    /* payoff_ratio_bps: payoff ratio in basis points (e.g., 20000 for 2:1) */

    if (win_rate_bps <= 0 || win_rate_bps >= 10000) {
        return 0;
    }

    if (payoff_ratio_bps <= 10000) {
        return 0;
    }

    int64_t b = payoff_ratio_bps - 10000;
    int64_t p = win_rate_bps;
    int64_t q = 10000 - win_rate_bps;

    /* f = (b*p - b*q) / (b * 10000) = p - q / 10000 */
    /* Scaled by 1000000: f_scaled = (b*p - b*q) * 1000000 / (b * 10000) */
    /* Simplifies to: (p - q) * 100000 */

    int64_t numerator = (int64_t)(p - q) * 100000;
    return numerator;
}
