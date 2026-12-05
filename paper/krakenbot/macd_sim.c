#include <stdint.h>

static int32_t ema(int32_t prev, int32_t price, int32_t alpha) {
    return prev + ((price - prev) * alpha / 1000);
}

void macd_sim(int32_t *out_macd, int32_t *out_sig, const int32_t *prices, int n) {
    if (n < 26) return;
    int32_t ema12 = prices[0], ema26 = prices[0], sig = prices[0];
    for (int i = 1; i < n; i++) {
        ema12 = ema(ema12, prices[i], 154);
        ema26 = ema(ema26, prices[i], 74);
        int32_t macd = ema12 - ema26;
        sig = ema(sig, macd, 200);
        if (i == n-1) { *out_macd = macd; *out_sig = sig; }
    }
}
