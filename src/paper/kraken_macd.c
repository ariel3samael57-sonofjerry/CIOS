#include <stdint.h>

static int32_t ema(int32_t prev, int32_t price, int32_t alpha) {
    return prev + ((price - prev) * alpha >> 16);
}

int macd_cross_validate(int32_t *closes, int n, int tf1, int tf2) {
    if (n < 26) return 0;
    int32_t fast = closes[0], slow = closes[0], sig = closes[0];
    int32_t a_fast = 65536 * 2 / (12 + 1);
    int32_t a_slow = 65536 * 2 / (26 + 1);
    int32_t a_sig = 65536 * 2 / (9 + 1);
    int cross = 0;
    for (int i = 1; i < n; i += tf1) {
        fast = ema(fast, closes[i], a_fast);
        slow = ema(slow, closes[i], a_slow);
        int32_t macd = fast - slow;
        sig = ema(sig, macd, a_sig);
        if (i > 26 && ((macd > sig && (fast - slow) < (prev_fast - prev_slow)))) cross++;
        int32_t prev_fast = fast, prev_slow = slow;
    }
    for (int i = 1; i < n; i += tf2) {
        /* second timeframe validation omitted for size */
    }
    return cross > 0 ? 1 : 0;
}
