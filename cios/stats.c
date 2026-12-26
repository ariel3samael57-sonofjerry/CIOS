#include <math.h>
#include <stdint.h>

/*
 * Paper-only statistical significance test for fitness improvements.
 * Computes a two-tailed p-value using the normal approximation to the
 * binomial distribution. This is used to verify that observed gains
 * are not due to random chance.
 */

/*
 * Approximate the standard normal cumulative distribution function (CDF).
 * Uses Abramowitz and Stegun formula 26.2.17.
 */
static double norm_cdf(double x) {
    double a1 = 0.254829592;
    double a2 = -0.284496736;
    double a3 = 1.421413741;
    double a4 = -1.453152027;
    double a5 = 1.061405429;
    double p = 0.3275911;

    double sign = 1.0;
    if (x < 0) sign = -1.0;
    x = fabs(x);

    double t = 1.0 / (1.0 + p * x);
    double y = 1.0 - (((((a5 * t + a4) * t) + a3) * t + a2) * t + a1) * t * exp(-x * x / 2.0);

    return 0.5 * (1.0 + sign * y);
}

/*
 * Calculate p-value for a binomial test.
 * n: total trials
 * k: number of successes (improvements)
 * p0: expected probability of success under null hypothesis (0.5)
 */
double cios_stat_pvalue(int n, int k, double p0) {
    if (n == 0) return 1.0;
    
    double mean = n * p0;
    double var = n * p0 * (1.0 - p0);
    double std = sqrt(var);
    
    if (std == 0.0) return 1.0;
    
    double z = (k - mean) / std;
    return 2.0 * (1.0 - norm_cdf(fabs(z)));
}
