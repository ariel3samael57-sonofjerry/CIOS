#include <stdbool.h>
#include <stdint.h>

typedef struct {
    double tenkan;
    double kijun;
    double senkou_a;
    double senkou_b;
} IchimokuState;

typedef struct {
    double close;
    double high;
    double low;
} Candle;

bool ichimoku_breakout(const Candle *candles, size_t n, IchimokuState *state) {
    if (n < 52) return false;

    double tenkan = 0.0, kijun = 0.0, senkou_a = 0.0, senkou_b = 0.0;
    
    // Simplified calculation for paper logic
    // In a real implementation, these would be computed from rolling windows
    // For this paper test, we assume the state is pre-computed or use a simple heuristic
    
    // Heuristic: Breakout when close crosses above the cloud (senkou_a/senkou_b)
    // and tenkan crosses above kijun
    
    if (state->senkou_a > state->senkou_b) {
        // Cloud is bullish
        if (candles[n-1].close > state->senkou_a && state->tenkan > state->kijun) {
            return true;
        }
    } else {
        // Cloud is bearish
        if (candles[n-1].close < state->senkou_b && state->tenkan < state->kijun) {
            return true;
        }
    }
    
    return false;
}
