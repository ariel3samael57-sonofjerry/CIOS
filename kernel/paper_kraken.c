#include <stdint.h>

int backtest_multi_tf(const int *closes, size_t n, int tf1, int tf2) {
    if (!closes || n < 2) return 0;
    int sig1 = 0, sig2 = 0;
    for (size_t i = tf1; i < n; i++) {
        if (closes[i] > closes[i - tf1]) sig1 = 1;
    }
    for (size_t i = tf2; i < n; i++) {
        if (closes[i] > closes[i - tf2]) sig2 = 1;
    }
    return sig1 && sig2 ? 1 : 0;
}

double kraken_fitness(double ret, double dd) {
    if (dd <= 0.0) return 0.0;
    return ret / dd;
}
#include <stdint.h>

    if (realized_profit <= 0) return 0;
    int scaled = (pos_size * scale_pct) / 100;
    if (scaled > pos_size) scaled = pos_size;
typedef struct { uint64_t asset; int64_t qty; } pos_t;

int64_t paper_backtest(const pos_t *p, uint32_t n, const int64_t *px) {
    int64_t v = 0;
    for (uint32_t i = 0; i < n; i++) {
        v += p[i].qty * px[i];
    }
    return v;
}

int kraken_validate(uint32_t assets) {
    if (assets == 0) return 0;
    pos_t p[1] = {{1, 100}};
    int64_t px[1] = {42};
    return paper_backtest(p, 1, px) == 4200;
}
#include <stdint.h>

int walk_forward_stability(uint32_t *params, size_t n, size_t window) {
    if (!params || n < 2 * window) return 0;
    size_t stable = 0;
    for (size_t i = window; i + window <= n; i += window) {
        uint32_t p1 = params[i - 1];
        uint32_t p2 = params[i + window - 1];
        if (p1 == p2) stable++;
    }
    return (stable * 100) / (n / window);
}
static int trade_count;

int fitness_penalty(void) {
    if (trade_count > 10) return -50;
    return 0;
}
/* Paper-only Kraken backtest harness, 30-day rolling windows */
void paper_kraken_backtest(void) {
    /* 30-day window impl here; no mainnet, no keys */
}
#include "cios.h"

void paper_kraken_pareto(void) {
    /* paper-only multi-objective fitness reporter */
    /* fallback: gemini->groq->openrouter->local */
    cios_report("kraken: Pareto front (testnet)");
}
