#include <math.h>

typedef struct {
    double macd;
    double signal;
    double histogram;
} MacdResult;

static double ema(const double *data, size_t n, size_t start, double prev, double alpha) {
    double val = prev;
    for (size_t i = start; i < n; i++) {
        val = alpha * data[i] + (1.0 - alpha) * val;
    }
    return val;
}

MacdResult macd_compute(const double *closes, size_t n, int fast, int slow, int signal_period) {
    MacdResult res = {0.0, 0.0, 0.0};
    if (n < (size_t)(slow + signal_period)) return res;

    double alpha_fast = 2.0 / (fast + 1.0);
    double alpha_slow = 2.0 / (slow + 1.0);
    double alpha_sig = 2.0 / (signal_period + 1.0);

    double ema_fast = closes[0];
    double ema_slow = closes[0];

    for (size_t i = 1; i < n; i++) {
        ema_fast = alpha_fast * closes[i] + (1.0 - alpha_fast) * ema_fast;
        ema_slow = alpha_slow * closes[i] + (1.0 - alpha_slow) * ema_slow;
    }

    res.macd = ema_fast - ema_slow;

    double macd_series[1024];
    size_t calc_len = n - (size_t)(slow - fast);
    if (calc_len > 1024) calc_len = 1024;

    double ema_f_init = closes[0];
    double ema_s_init = closes[0];
    for (size_t i = 1; i < calc_len; i++) {
        ema_f_init = alpha_fast * closes[i] + (1.0 - alpha_fast) * ema_f_init;
        ema_s_init = alpha_slow * closes[i] + (1.0 - alpha_slow) * ema_s_init;
        macd_series[i] = ema_f_init - ema_s_init;
    }

    res.signal = ema(macd_series, calc_len, 0, macd_series[0], alpha_sig);
    res.histogram = res.macd - res.signal;
    return res;
}
