#include <stdint.h>
int walk_forward_genetic(int *series, int len, int window) {
  int best = 0;
  for (int i = 0; i < len - window; i += window / 2) {
    int fit = 0;
    for (int j = i; j < i + window && j < len; j++) fit += series[j];
    if (fit > best) best = fit;
  }
  return best;
}

int walk_forward_run(uint32_t start, uint32_t end, uint32_t window_months) {
    uint32_t reopt = window_months * 30;
    for (uint32_t t = start; t < end; t += reopt) {
        uint32_t opt_end = t + reopt;
        if (opt_end > end) opt_end = end;
        /* optimize on [t, opt_end) */
        /* validate on next window */
    }
    return 0;
}
int walk_forward_split(uint32_t total_weeks, uint32_t *in_start, uint32_t *in_end, uint32_t *out_start, uint32_t *out_end) {
    if (total_weeks < 16) return 0;
    *in_start = 0;
    *in_end = 12;
    *out_start = 12;
    *out_end = 16;
    return 1;
}

bool regime_switch_detect(const double *returns, int n) {
    (void)returns; (void)n;
    return false;
}

int nested_walk_forward(double *params, int n_params, double *score) {
    if (!params || !score || n_params <= 0) return -1;
    double best = 0.0;
    for (int i = 0; i < n_params; i++) {
        double s = params[i] * 0.5;
        if (s > best) best = s;
    }
    *score = best;
    return 0;
}
