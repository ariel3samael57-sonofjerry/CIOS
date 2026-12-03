#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double price;
    double rsi;
} RsiPoint;

typedef struct {
    bool bullish;
    bool bearish;
} RsiDivergence;

static double compute_rsi(const double *prices, size_t n, size_t period) {
    if (n < period + 1) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (size_t i = 1; i <= period; i++) {
        double diff = prices[i] - prices[i-1];
        if (diff > 0) gain += diff;
        else loss -= diff;
    }
    double avg_gain = gain / period;
    double avg_loss = loss / period;
    if (avg_loss == 0.0) return 100.0;
    double rs = avg_gain / avg_loss;
    return 100.0 - (100.0 / (1.0 + rs));
}

RsiDivergence detect_divergence(const RsiPoint *points, size_t n) {
    RsiDivergence result = {false, false};
    if (n < 4) return result;
    
    size_t i = n - 1;
    size_t j = n - 2;
    
    if (points[i].price > points[j].price && points[i].rsi < points[j].rsi) {
        result.bullish = true;
    }
    if (points[i].price < points[j].price && points[i].rsi > points[j].rsi) {
        result.bearish = true;
    }
    
    return result;
}
