static double vrsi(const double *p, const double *v, int n) {
  if (n < 2) return 50.0;
  double up = 0, dn = 0, w = 0;
  for (int i = 1; i < n; i++) {
    double d = p[i] - p[i-1];
    double vw = v[i];
    if (d > 0) up += d * vw; else dn -= d * vw;
    w += vw;
  }
  if (w == 0) return 50.0;
  double rs = (dn == 0) ? 100 : (up / dn);
  return 100 - (100 / (1 + rs));
}
/* paper-only MACD hist filter */
double macd_hist_filter(double macd, double sig) {
    return macd - sig;
}
#include <stdint.h>

double macd_crossover(double ema12, double ema26) {
    if (ema12 > ema26) return 1.0;
    if (ema12 < ema26) return -1.0;
    return 0.0;
}
#include "indicators.h"

macd_result_t macd_compute(const double *closes, size_t n,
                           int fast_period, int slow_period, int signal_period) {
    macd_result_t result = {0.0, 0.0, 0.0};
    if (n < (size_t)slow_period) return result;

    double fast_alpha = 2.0 / (fast_period + 1.0);
    double slow_alpha = 2.0 / (slow_period + 1.0);
    double signal_alpha = 2.0 / (signal_period + 1.0);

    double fast_ema = closes[0];
    double slow_ema = closes[0];
    double signal_ema = 0.0;
    int signal_initialized = 0;

    for (size_t i = 1; i < n; i++) {
        fast_ema = ema_update(fast_ema, closes[i], fast_alpha);
        slow_ema = ema_update(slow_ema, closes[i], slow_alpha);

        double macd_line = fast_ema - slow_ema;

        if (!signal_initialized) {
            signal_ema = macd_line;
            signal_initialized = 1;
        } else {
            signal_ema = ema_update(signal_ema, macd_line, signal_alpha);
        }

        if (i == n - 1) {
            result.macd = macd_line;
            result.signal = signal_ema;
            result.histogram = macd_line - signal_ema;
        }
    }

    return result;
}

stochastic_result_t stochastic_compute(const double *highs, const double *lows,
                                       const double *closes, size_t n,
                                       int k_period, int d_period) {
    stochastic_result_t result = {0.0, 0.0};
    if (n < (size_t)k_period) return result;

    double highest_high = highs[n - k_period];
    double lowest_low = lows[n - k_period];

    for (int i = 1; i < k_period; i++) {
        size_t idx = n - k_period + i;
        if (highs[idx] > highest_high) highest_high = highs[idx];
        if (lows[idx] < lowest_low) lowest_low = lows[idx];
    }

    double current_close = closes[n - 1];
    double range = highest_high - lowest_low;

    if (range == 0.0) {
        result.k = 50.0;
    } else {
        result.k = 100.0 * (current_close - lowest_low) / range;
    }

    if (n < (size_t)(k_period + d_period - 1)) {
        result.d = result.k;
        return result;
    }

    double d_sum = 0.0;
    for (int i = 0; i < d_period; i++) {
        size_t idx = n - d_period + i;
        double hh = highs[idx - k_period + 1];
        double ll = lows[idx - k_period + 1];
        for (int j = 1; j < k_period; j++) {
            size_t jdx = idx - k_period + 1 + j;
            if (highs[jdx] > hh) hh = highs[jdx];
            if (lows[jdx] < ll) ll = lows[jdx];
        }
        double r = hh - ll;
        double k_val = (r == 0.0) ? 50.0 : 100.0 * (closes[idx] - ll) / r;
        d_sum += k_val;
    }
    result.d = d_sum / d_period;

    return result;
}
