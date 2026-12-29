#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double open;
    double high;
    double low;
    double close;
} Candles;

typedef struct {
    double tenkan_sen;
    double kijun_sen;
    double senkou_span_a;
    double senkou_span_b;
    double chikou_span;
} IchimokuState;

typedef struct {
    int tenkan_period;
    int kijun_period;
    int senkou_span_b_period;
    int displacement;
} IchimokuConfig;

static double avg_high_low(const Candles *candles, int start, int len) {
    double sum = 0.0;
    for (int i = 0; i < len; i++) {
        sum += (candles[start + i].high + candles[start + i].low) / 2.0;
    }
    return sum / len;
}

static double avg_close(const Candles *candles, int start, int len) {
    double sum = 0.0;
    for (int i = 0; i < len; i++) {
        sum += candles[start + i].close;
    }
    return sum / len;
}

void ichimoku_update(const Candles *candles, int current_index, const IchimokuConfig *cfg, IchimokuState *state) {
    if (current_index < cfg->senkou_span_b_period - 1) {
        state->tenkan_sen = 0.0;
        state->kijun_sen = 0.0;
        state->senkou_span_a = 0.0;
        state->senkou_span_b = 0.0;
        state->chikou_span = 0.0;
        return;
    }

    int tenkan_start = current_index - cfg->tenkan_period + 1;
    int kijun_start = current_index - cfg->kijun_period + 1;
    int senkou_b_start = current_index - cfg->senkou_span_b_period + 1;

    state->tenkan_sen = avg_high_low(candles, tenkan_start, cfg->tenkan_period);
    state->kijun_sen = avg_high_low(candles, kijun_start, cfg->kijun_period);
    state->senkou_span_a = (state->tenkan_sen + state->kijun_sen) / 2.0;
    state->senkou_span_b = avg_high_low(candles, senkou_b_start, cfg->senkou_span_b_period);
    state->chikou_span = candles[current_index].close;
}

typedef enum {
    SIGNAL_NONE,
    SIGNAL_BUY,
    SIGNAL_SELL
} Signal;

Signal ichimoku_cloud_breakout_signal(const Candles *candles, int current_index, const IchimokuConfig *cfg, const IchimokuState *prev_state, const IchimokuState *curr_state) {
    if (current_index < cfg->senkou_span_b_period - 1) {
        return SIGNAL_NONE;
    }

    double prev_cloud_top = (prev_state->senkou_span_a > prev_state->senkou_span_b) ? prev_state->senkou_span_a : prev_state->senkou_span_b;
    double prev_cloud_bottom = (prev_state->senkou_span_a < prev_state->senkou_span_b) ? prev_state->senkou_span_a : prev_state->senkou_span_b;
    
    double curr_cloud_top = (curr_state->senkou_span_a > curr_state->senkou_span_b) ? curr_state->senkou_span_a : curr_state->senkou_span_b;
    double curr_cloud_bottom = (curr_state->senkou_span_a < curr_state->senkou_span_b) ? curr_state->senkou_span_a : curr_state->senkou_span_b;

    double prev_close = candles[current_index - 1].close;
    double curr_close = candles[current_index].close;

    bool prev_above = prev_close > prev_cloud_top;
    bool prev_below = prev_close < prev_cloud_bottom;
    
    bool curr_above = curr_close > curr_cloud_top;
    bool curr_below = curr_close < curr_cloud_bottom;

    if (prev_below && curr_above) {
        return SIGNAL_BUY;
    } else if (prev_above && curr_below) {
        return SIGNAL_SELL;
    }

    return SIGNAL_NONE;
}

typedef struct {
    int trades;
    double total_return;
    double max_drawdown;
} BacktestResult;

BacktestResult backtest_ichimoku_cloud_breakout(const Candles *candles, int count, const IchimokuConfig *cfg) {
    BacktestResult result = {0, 0.0, 0.0};
    if (count < cfg->senkou_span_b_period + 1) {
        return result;
    }

    IchimokuState prev_state = {0};
    IchimokuState curr_state = {0};
    
    double entry_price = 0.0;
    double peak_equity = 1.0;
    double equity = 1.0;
    bool in_position = false;

    for (int i = 0; i < count; i++) {
        ichimoku_update(candles, i, cfg, &curr_state);
        
        if (i > 0) {
            Signal sig = ichimoku_cloud_breakout_signal(candles, i, cfg, &prev_state, &curr_state);
            
            if (sig == SIGNAL_BUY && !in_position) {
                entry_price = candles[i].close;
                in_position = true;
                result.trades++;
            } else if (sig == SIGNAL_SELL && in_position) {
                double ret = (candles[i].close - entry_price) / entry_price;
                equity *= (1.0 + ret);
                in_position = false;
            }
        }

        if (equity > peak_equity) {
            peak_equity = equity;
        }
        double dd = (peak_equity - equity) / peak_equity;
        if (dd > result.max_drawdown) {
            result.max_drawdown = dd;
        }

        prev_state = curr_state;
    }

    if (in_position) {
        double ret = (candles[count - 1].close - entry_price) / entry_price;
        equity *= (1.0 + ret);
    }

    result.total_return = equity - 1.0;
    return result;
}
