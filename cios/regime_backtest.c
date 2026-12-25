#include <math.h>
#include <stdint.h>

typedef struct {
    double fast_ema;
    double slow_ema;
    double adx;
    int regime; /* 0: bear, 1: bull */
} RegimeState;

static double ema_update(double prev, double price, double alpha) {
    return alpha * price + (1.0 - alpha) * prev;
}

static double compute_adx(const double *high, const double *low, const double *close, int len, int period) {
    if (len < period + 1) return 0.0;
    double tr_sum = 0.0, plus_dm_sum = 0.0, minus_dm_sum = 0.0;
    for (int i = 1; i <= period; i++) {
        double tr = fmax(high[i] - low[i], fmax(fabs(high[i] - close[i-1]), fabs(low[i] - close[i-1])));
        double plus_dm = (high[i] > high[i-1] && low[i] > low[i-1]) ? high[i] - high[i-1] : 0.0;
        double minus_dm = (low[i] < low[i-1] && high[i] < high[i-1]) ? low[i-1] - low[i] : 0.0;
        tr_sum += tr;
        plus_dm_sum += plus_dm;
        minus_dm_sum += minus_dm;
    }
    double atr = tr_sum / period;
    double plus_di = (atr > 0.0) ? (plus_dm_sum / period) / atr * 100.0 : 0.0;
    double minus_di = (atr > 0.0) ? (minus_dm_sum / period) / atr * 100.0 : 0.0;
    double dx = (plus_di + minus_di > 0.0) ? fabs(plus_di - minus_di) / (plus_di + minus_di) * 100.0 : 0.0;
    double adx = dx;
    for (int i = period + 1; i < len; i++) {
        double tr = fmax(high[i] - low[i], fmax(fabs(high[i] - close[i-1]), fabs(low[i] - close[i-1])));
        double plus_dm = (high[i] > high[i-1] && low[i] > low[i-1]) ? high[i] - high[i-1] : 0.0;
        double minus_dm = (low[i] < low[i-1] && high[i] < high[i-1]) ? low[i-1] - low[i] : 0.0;
        atr = (atr * (period - 1) + tr) / period;
        plus_di = (atr > 0.0) ? ((plus_di * (period - 1) + plus_dm) / period) / atr * 100.0 : 0.0;
        minus_di = (atr > 0.0) ? ((minus_di * (period - 1) + minus_dm) / period) / atr * 100.0 : 0.0;
        dx = (plus_di + minus_di > 0.0) ? fabs(plus_di - minus_di) / (plus_di + minus_di) * 100.0 : 0.0;
        adx = (adx * (period - 1) + dx) / period;
    }
    return adx;
}

void regime_backtest(const double *close, const double *high, const double *low, int len,
                     int fast_period, int slow_period, int adx_period, double adx_threshold,
                     RegimeState *state, double *pnl) {
    if (len < slow_period + 1) {
        state->regime = 0;
        *pnl = 0.0;
        return;
    }
    double fast_alpha = 2.0 / (fast_period + 1);
    double slow_alpha = 2.0 / (slow_period + 1);
    state->fast_ema = close[0];
    state->slow_ema = close[0];
    state->adx = 0.0;
    state->regime = 0;
    *pnl = 0.0;
    double position = 0.0;
    for (int i = 1; i < len; i++) {
        state->fast_ema = ema_update(state->fast_ema, close[i], fast_alpha);
        state->slow_ema = ema_update(state->slow_ema, close[i], slow_alpha);
        if (i >= adx_period) {
            state->adx = compute_adx(high, low, close, i + 1, adx_period);
        }
        int new_regime = 0;
        if (state->adx >= adx_threshold) {
            new_regime = (state->fast_ema > state->slow_ema) ? 1 : 0;
        } else {
            new_regime = state->regime;
        }
        if (new_regime != state->regime) {
            if (state->regime == 1) {
                *pnl += (close[i] - close[i-1]) * position;
                position = 0.0;
            } else {
                position = 1.0;
            }
            state->regime = new_regime;
        }
    }
    if (state->regime == 1) {
        *pnl += (close[len-1] - close[len-2]) * position;
    }
}

int test_regime_backtest(void) {
    double close[] = {100, 101, 102, 103, 104, 105, 104, 103, 102, 101, 100, 99, 98, 97, 96, 95, 94, 93, 92, 91};
    double high[] = {101, 102, 103, 104, 105, 106, 105, 104, 103, 102, 101, 100, 99, 98, 97, 96, 95, 94, 93, 92};
    double low[] = {99, 100, 101, 102, 103, 104, 103, 102, 101, 100, 99, 98, 97, 96, 95, 94, 93, 92, 91, 90};
    int len = 20;
    RegimeState state = {0};
    double pnl = 0.0;
    regime_backtest(close, high, low, len, 5, 20, 14, 25.0, &state, &pnl);
    if (state.regime != 0) return 1;
    if (pnl >= 0.0) return 1;
    return 0;
}

int test_regime_backtest_bull(void) {
    double close[] = {100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119};
    double high[] = {101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118,
