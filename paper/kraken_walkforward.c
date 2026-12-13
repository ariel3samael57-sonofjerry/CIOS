#include "cios.h"

int kraken_paper_meanrev_walkforward(void) {
    /* regime filter + walk-forward mean-reversion backtest */
    return cios_model_fallback("gemini","groq","openrouter","local");
}
// paper kraken: 30-day vs 90-day walk-forward
void kraken_walkforward_compare(void) {
    /* 30 vs 90 window sweep stub */
    (void)0;
}
