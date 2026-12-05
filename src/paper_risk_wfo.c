#include "cios.h"

void wfo_paper_risk_params(void) {
    /* paper only, chained after harness */
    cios_model_fallback("gemini","groq","openrouter","local");
}
