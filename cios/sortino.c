#include <math.h>
#include <stddef.h>

typedef struct {
    double mean;
    double downside_dev;
    double ratio;
} SortinoResult;

SortinoResult compute_sortino(const double *returns, size_t n, double target_return) {
    SortinoResult result = {0.0, 0.0, 0.0};
    if (n == 0 || returns == NULL) {
        return result;
    }

    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += returns[i];
    }
    result.mean = sum / (double)n;

    double sum_sq = 0.0;
    for (size_t i = 0; i < n; i++) {
        double diff = returns[i] - target_return;
        if (diff < 0.0) {
            sum_sq += diff * diff;
        }
    }

    if (sum_sq > 0.0) {
        result.downside_dev = sqrt(sum_sq / (double)n);
        if (result.downside_dev > 0.0) {
            result.ratio = (result.mean - target_return) / result.downside_dev;
        }
    }

    return result;
}

SortinoResult compute_sortino_default(const double *returns, size_t n) {
    return compute_sortino(returns, n, 0.0);
}
