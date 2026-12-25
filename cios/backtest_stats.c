#include <stdint.h>
#include <math.h>

typedef struct {
    double mean;
    double std;
    int n;
} Stats;

Stats compute_stats(const double *data, int n) {
    Stats s = {0, 0, n};
    if (n <= 0) return s;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += data[i];
    s.mean = sum / n;
    if (n > 1) {
        double sq_sum = 0.0;
        for (int i = 0; i < n; i++) {
            double diff = data[i] - s.mean;
            sq_sum += diff * diff;
        }
        s.std = sqrt(sq_sum / (n - 1));
    }
    return s;
}

double bootstrap_p_value(const double *observed, int n_obs,
                         const double *baseline, int n_base,
                         int n_boot, double threshold) {
    if (n_obs <= 0 || n_base <= 0 || n_boot <= 0) return 1.0;
    
    Stats base_stats = compute_stats(baseline, n_base);
    double base_mean = base_stats.mean;
    
    int count = 0;
    for (int b = 0; b < n_boot; b++) {
        double boot_sum = 0.0;
        for (int i = 0; i < n_obs; i++) {
            int idx = (b * 31 + i * 17) % n_obs;
            boot_sum += observed[idx];
        }
        double boot_mean = boot_sum / n_obs;
        if (boot_mean >= base_mean + threshold) {
            count++;
        }
    }
    return (double)count / n_boot;
}
