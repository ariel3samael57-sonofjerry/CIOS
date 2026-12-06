#include <stdint.h>
#include <stddef.h>

typedef struct {
    double value;
    int valid;
} IndicatorResult;

IndicatorResult cios_sma(const double *prices, size_t n, size_t period) {
    IndicatorResult res = {0.0, 0};
    if (prices == NULL || n == 0 || period == 0 || period > n) {
        return res;
    }

    double sum = 0.0;
    for (size_t i = n - period; i < n; i++) {
        sum += prices[i];
    }

    res.value = sum / (double)period;
    res.valid = 1;
    return res;
}

IndicatorResult cios_ema(const double *prices, size_t n, size_t period) {
    IndicatorResult res = {0.0, 0};
    if (prices == NULL || n == 0 || period == 0 || period > n) {
        return res;
    }

    double k = 2.0 / (double)(period + 1);
    
    // Initialize EMA with SMA of the first 'period' values
    double sum = 0.0;
    for (size_t i = 0; i < period; i++) {
        sum += prices[i];
    }
    double ema = sum / (double)period;

    // Calculate EMA for the remaining values
    for (size_t i = period; i < n; i++) {
        ema = (prices[i] * k) + (ema * (1.0 - k));
    }

    res.value = ema;
    res.valid = 1;
    return res;
}

IndicatorResult cios_rsi(const double *prices, size_t n, size_t period) {
    IndicatorResult res = {0.0, 0};
    if (prices == NULL || n < period + 1 || period == 0) {
        return res;
    }

    double avg_gain = 0.0;
    double avg_loss = 0.0;

    // Calculate average gain and loss for the first 'period' changes
    for (size_t i = 1; i <= period; i++) {
        double change = prices[i] - prices[i - 1];
        if (change > 0) {
            avg_gain += change;
        } else {
            avg_loss += -change;
        }
    }
    avg_gain /= (double)period;
    avg_loss /= (double)period;

    // Calculate RSI for the remaining values
    for (size_t i = period + 1; i < n; i++) {
        double change = prices[i] - prices[i - 1];
        double gain = (change > 0) ? change : 0.0;
        double loss = (change < 0) ? -change : 0.0;

        avg_gain = ((avg_gain * (period - 1)) + gain) / (double)period;
        avg_loss = ((avg_loss * (period - 1)) + loss) / (double)period;
    }

    double rs = (avg_loss == 0.0) ? 100.0 : (avg_gain / avg_loss);
    double rsi = 100.0 - (100.0 / (1.0 + rs));

    res.value = rsi;
    res.valid = 1;
    return res;
}
