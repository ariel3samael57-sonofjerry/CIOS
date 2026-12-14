#include <math.h>

double cios_paper_r2(const double *obs, const double *pred, int n) {
    if (n < 2) return 0.0;
    double sum_obs = 0.0, sum_pred = 0.0;
    for (int i = 0; i < n; i++) {
        sum_obs += obs[i];
        sum_pred += pred[i];
    }
    double mean_obs = sum_obs / n;
    double ss_tot = 0.0, ss_res = 0.0;
    for (int i = 0; i < n; i++) {
        double d = obs[i] - mean_obs;
        ss_tot += d * d;
        double e = obs[i] - pred[i];
        ss_res += e * e;
    }
    if (ss_tot == 0.0) return 0.0;
    return 1.0 - (ss_res / ss_tot);
}
