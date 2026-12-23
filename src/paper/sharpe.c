#include "sharpe.h"
#include <math.h>

double sharpe_ratio(const double *returns, size_t n, double risk_free_annual, int periods_per_year)
{
    if (n < 2 || periods_per_year <= 0) {
        return 0.0;
    }

    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += returns[i];
    }
    double mean = sum / n;

    double var_sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double diff = returns[i] - mean;
        var_sum += diff * diff;
    }
    double variance = var_sum / (n - 1);
    double stddev = sqrt(variance);

    if (stddev == 0.0) {
        return 0.0;
    }

    double risk_free_period = risk_free_annual / periods_per_year;
    double excess_return = mean - risk_free_period;
    double annualized_excess = excess_return * periods_per_year;
    double annualized_stddev = stddev * sqrt((double)periods_per_year);

    return annualized_excess / annualized_stddev;
}
