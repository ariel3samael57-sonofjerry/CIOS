#include "cios.h"

int ichimoku_backtest_paper(const char *chain) {
    if (!chain) return -1;
    /* paper-only, no live */
    return cios_model_fallback(chain);
}
