#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double price;
    double volume;
} cios_tick_t;

typedef struct {
    int64_t ts;
    double close;
    double high;
    double low;
    double volume;
} cios_candle_t;

typedef struct {
    int64_t timeframe_ms;
    cios_candle_t candles[100];
    int count;
} cios_tf_state_t;

typedef struct {
    cios_tf_state_t tf_1m;
    cios_tf_state_t tf_5m;
    cios_tf_state_t tf_15m;
} cios_mtf_state_t;

static double compute_rsi(const cios_candle_t *candles, int count) {
    if (count < 15) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (int i = count - 14; i < count; i++) {
        double diff = candles[i].close - candles[i-1].close;
        if (diff > 0) gain += diff;
        else loss -= diff;
    }
    double avg_gain = gain / 14.0;
    double avg_loss = loss / 14.0;
    if (avg_loss == 0.0) return 100.0;
    double rs = avg_gain / avg_loss;
    return 100.0 - (100.0 / (1.0 + rs));
}

int cios_mtf_aggregate(cios_mtf_state_t *state) {
    double rsi_1m = compute_rsi(state->tf_1m.candles, state->tf_1m.count);
    double rsi_5m = compute_rsi(state->tf_5m.candles, state->tf_5m.count);
    double rsi_15m = compute_rsi(state->tf_15m.candles, state->tf_15m.count);
    
    double weighted_rsi = (rsi_1m * 0.2) + (rsi_5m * 0.3) + (rsi_15m * 0.5);
    
    if (weighted_rsi < 30.0) return 1;
    if (weighted_rsi > 70.0) return -1;
    return 0;
}
