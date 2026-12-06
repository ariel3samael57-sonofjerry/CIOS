/* CIOS Kraken-bot reports: Sharpe-ratio risk metric.
 * Freestanding C11, no libc, no libm, no external services.
 * Paper/testnet only. Deterministic, allocation-free.
 */

#include <stddef.h>

/* Newton-Raphson square root; avoids a libm dependency. */
static double kraken_sqrt(double x)
{
    double g;
    int i;

    if (x <= 0.0)
        return 0.0;
    g = x > 1.0 ? x : 1.0;
    for (i = 0; i < 32; i++)
        g = 0.5 * (g + x / g);
    return g;
}

/* Sharpe ratio of a return series.
 * returns: per-period returns (e.g. fractional PnL per bar)
 * n: number of samples (>= 2)
 * rf: risk-free return per period (use 0.0 for paper backtests)
 * out: receives the Sharpe ratio
 * periods_per_year: annualisation factor (e.g. 365 or 8760); <=0 disables
 * Returns 0 on success, -1 on bad input, -2 on zero variance.
 */
int kraken_sharpe(const double *returns, size_t n, double rf,
                  double periods_per_year, double *out)
{
    double sum = 0.0;
    double mean;
    double var = 0.0;
    double sd;
    size_t i;

    if (returns == NULL || out == NULL || n < 2)
        return -1;

    for (i = 0; i < n; i++)
        sum += returns[i];
    mean = sum / (double)n;

    for (i = 0; i < n; i++) {
        double d = returns[i] - mean;
        var += d * d;
    }
    var /= (double)(n - 1);
    sd = kraken_sqrt(var);
    if (sd <= 0.0)
        return -2;

    *out = (mean - rf) / sd;
    if (periods_per_year > 0.0)
        *out *= kraken_sqrt(periods_per_year);
    return 0;
}
