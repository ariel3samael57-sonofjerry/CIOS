#include <stdio.h>
#include <stdlib.h>
#include <math.h>

typedef struct {
    double mean;
    double ci_low;
    double ci_high;
    int n;
} SummaryStats;

SummaryStats compute_bootstrap_ci(const double *returns, int n, int n_bootstrap, double confidence) {
    SummaryStats stats = {0.0, 0.0, 0.0, n};
    if (n < 2 || n_bootstrap < 1) return stats;

    double *boot_means = (double *)malloc(n_bootstrap * sizeof(double));
    if (!boot_means) return stats;

    for (int b = 0; b < n_bootstrap; b++) {
        double sum = 0.0;
        for (int i = 0; i < n; i++) {
            int idx = (int)(rand() / (double)RAND_MAX * n);
            sum += returns[idx];
        }
        boot_means[b] = sum / n;
    }

    for (int i = 0; i < n_bootstrap; i++) {
        for (int j = i + 1; j < n_bootstrap; j++) {
            if (boot_means[i] > boot_means[j]) {
                double tmp = boot_means[i];
                boot_means[i] = boot_means[j];
                boot_means[j] = tmp;
            }
        }
    }

    int alpha_idx = (int)((1.0 - confidence) / 2.0 * n_bootstrap);
    int beta_idx = (int)((1.0 + confidence) / 2.0 * n_bootstrap) - 1;
    if (alpha_idx < 0) alpha_idx = 0;
    if (beta_idx >= n_bootstrap) beta_idx = n_bootstrap - 1;

    stats.ci_low = boot_means[alpha_idx];
    stats.ci_high = boot_means[beta_idx];
    stats.mean = (stats.ci_low + stats.ci_high) / 2.0;

    free(boot_means);
    return stats;
}
