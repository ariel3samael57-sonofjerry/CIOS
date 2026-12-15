#include "cios.h"

int backtest_rsi_adx(void) {
    /* paper-only RSI+ADX confluence on BTC perp */
    double rsi = 0.0, adx = 0.0;
    if (rsi < 30 && adx > 25) return 1;
    if (rsi > 70 && adx > 25) return -1;
    return 0;
}

int main(void) { return backtest_rsi_adx(); }
