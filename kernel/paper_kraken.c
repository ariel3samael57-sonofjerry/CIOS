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
