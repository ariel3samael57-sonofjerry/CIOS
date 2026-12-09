#include "report.h"

void krakenbot_leaderboard(double *scores, size_t n, double *ci_low, double *ci_high) {
    if (n < 2) return;
    double mean = 0.0;
    for (size_t i = 0; i < n; i++) mean += scores[i];
    mean /= n;
    double var = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = scores[i] - mean;
        var += d * d;
    }
    var /= (n - 1);
    double se = (var > 0) ? sqrt(var / n) : 0.0;
    *ci_low = mean - 1.96 * se;
    *ci_high = mean + 1.96 * se;
}
