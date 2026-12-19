#include <stddef.h>
#include <math.h>

double paper_omega_ratio(const double *returns, size_t n, double threshold)
{
    if (!returns || n == 0) {
        return NAN;
    }

    double sum_gains = 0.0;
    double sum_losses = 0.0;
    size_t count_gains = 0;
    size_t count_losses = 0;

    for (size_t i = 0; i < n; i++) {
        double r = returns[i];
        if (!isfinite(r)) {
            continue;
        }
        double excess = r - threshold;
        if (excess > 0.0) {
            sum_gains += excess;
            count_gains++;
        } else if (excess < 0.0) {
            sum_losses += -excess;
            count_losses++;
        }
    }

    if (count_losses == 0) {
        return INFINITY;
    }
    if (count_gains == 0) {
        return 0.0;
    }

    double avg_gain = sum_gains / count_gains;
    double avg_loss = sum_losses / count_losses;

    return avg_gain / avg_loss;
}

double paper_omega_ratio_full(const double *returns, size_t n, double threshold)
{
    if (!returns || n == 0) {
        return NAN;
    }

    double sum_pos = 0.0;
    double sum_neg = 0.0;

    for (size_t i = 0; i < n; i++) {
        double r = returns[i];
        if (!isfinite(r)) {
            continue;
        }
        double excess = r - threshold;
        if (excess > 0.0) {
            sum_pos += excess;
        } else {
            sum_neg += -excess;
        }
    }

    if (sum_neg == 0.0) {
        return INFINITY;
    }
    return sum_pos / sum_neg;
}
