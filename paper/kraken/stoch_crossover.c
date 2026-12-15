#include <stdint.h>

typedef struct { double high, low, close; } bar_t;

static double stoch_k(const bar_t *b, int n, int i) {
    double hh = b[i].high, ll = b[i].low;
    for (int j = i - n + 1; j <= i; ++j) {
        if (b[j].high > hh) hh = b[j].high;
        if (b[j].low < ll) ll = b[j].low;
    }
    return (b[i].close - ll) / (hh - ll) * 100.0;
}

int stoch_crossover_backtest(const bar_t *bars, int len, int n, int d) {
    int cross = 0;
    for (int i = n + d; i < len; ++i) {
        double k = stoch_k(bars, n, i);
        double prev_k = stoch_k(bars, n, i - 1);
        if (prev_k < 20 && k > 20) ++cross;
    }
    return cross;
}
