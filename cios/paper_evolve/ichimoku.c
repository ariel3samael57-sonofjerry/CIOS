#include "regime.h"

int ichimoku_regime(double *prices, size_t n) {
    if (n < 52) return 0;
    double span_a = (prices[n-9] + prices[n-26]) / 2;
    double span_b = (prices[n-26] + prices[n-52]) / 2;
    return prices[n-1] > span_a && prices[n-1] > span_b ? 1 : -1;
}
