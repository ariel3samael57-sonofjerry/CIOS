#include "cios.h"

void paper_kraken_pareto(void) {
    /* paper-only multi-objective fitness reporter */
    /* fallback: gemini->groq->openrouter->local */
    cios_report("kraken: Pareto front (testnet)");
}
