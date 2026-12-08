#include "indicators.h"

int sma_crossover(double *prices, size_t n, int period) {
    if (n < period * 2) return 0;
    double sma1 = 0, sma2 = 0;
    for (size_t i = n - period; i < n; i++) sma1 += prices[i];
    for (size_t i = n - period * 2; i < n - period; i++) sma2 += prices[i];
    sma1 /= period; sma2 /= period;
    return (sma1 > sma2 && prices[n-2] <= prices[n-1]) ? 1 : 0;
}
