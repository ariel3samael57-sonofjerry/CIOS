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
