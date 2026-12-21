#include <math.h>
#include <stdbool.h>

typedef struct {
    double value;
    bool valid;
} IndicatorResult;

IndicatorResult rsi_compute(const double *prices, int n, int period) {
    IndicatorResult res = {0.0, false};
    if (n < period + 1 || period < 1) return res;

    double avg_gain = 0.0;
    double avg_loss = 0.0;

    for (int i = 1; i <= period; i++) {
        double change = prices[i] - prices[i - 1];
        if (change > 0) avg_gain += change;
        else avg_loss -= change;
    }
    avg_gain /= period;
    avg_loss /= period;

    for (int i = period + 1; i < n; i++) {
        double change = prices[i] - prices[i - 1];
        double gain = change > 0 ? change : 0.0;
        double loss = change < 0 ? -change : 0.0;
        avg_gain = (avg_gain * (period - 1) + gain) / period;
        avg_loss = (avg_loss * (period - 1) + loss) / period;
    }

    if (avg_loss == 0.0) {
        res.value = 100.0;
    } else {
        double rs = avg_gain / avg_loss;
        res.value = 100.0 - (100.0 / (1.0 + rs));
    }
    res.valid = true;
    return res;
}

bool rsi_signal_confirmation(const double *prices, int n, int period, double overbought, double oversold) {
    if (n < period + 2) return false;
    IndicatorResult curr = rsi_compute(prices, n, period);
    IndicatorResult prev = rsi_compute(prices, n - 1, period);
    if (!curr.valid || !prev.valid) return false;
    if (curr.value > overbought && prev.value <= overbought) return true;
    if (curr.value < oversold && prev.value >= oversold) return true;
    return false;
}
