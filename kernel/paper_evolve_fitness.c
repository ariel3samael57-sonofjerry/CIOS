/* SPDX-License-Identifier: Apache-2.0 */
/* Paper-evolve fitness with Calmar ratio metric */
#include <stddef.h>
#include <stdint.h>
#include <math.h>

#define FITNESS_MAX_SAMPLES 1024

struct fitness_sample {
    double equity;
    double timestamp;
};

struct fitness_result {
    double calmar_ratio;
    double max_drawdown;
    double annualized_return;
    int valid;
};

static double max_drawdown(const struct fitness_sample *samples, size_t n)
{
    if (n == 0) return 0.0;
    double peak = samples[0].equity;
    double max_dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (samples[i].equity > peak) {
            peak = samples[i].equity;
        } else {
            double dd = (peak - samples[i].equity) / peak;
            if (dd > max_dd) max_dd = dd;
        }
    }
    return max_dd;
}

static double annualized_return(const struct fitness_sample *samples, size_t n)
{
    if (n < 2) return 0.0;
    double start = samples[0].equity;
    double end = samples[n - 1].equity;
    double total_return = (end - start) / start;
    double days = (samples[n - 1].timestamp - samples[0].timestamp) / 86400.0;
    if (days <= 0.0) return 0.0;
    double years = days / 365.25;
    return pow(1.0 + total_return, 1.0 / years) - 1.0;
}

struct fitness_result fitness_calmar(const struct fitness_sample *samples, size_t n)
{
    struct fitness_result res = {0};
    if (n < 2) {
        res.valid = 0;
        return res;
    }
    res.max_drawdown = max_drawdown(samples, n);
    res.annualized_return = annualized_return(samples, n);
    if (res.max_drawdown > 0.0) {
        res.calmar_ratio = res.annualized_return / res.max_drawdown;
    } else {
        res.calmar_ratio = res.annualized_return > 0.0 ? 1e9 : 0.0;
    }
    res.valid = 1;
    return res;
}
