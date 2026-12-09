#include "cios.h"

void generate_equity_reports(void) {
    /* paper-only, 30 strategies, cios-model fallback: gemini,groq,openrouter,local */
    for (int i = 0; i < 30; i++) {
        equity_curve(i);
    }
}
