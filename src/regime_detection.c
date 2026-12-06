#include <math.h>
#include <stdlib.h>
#include "regime_detection.h"

void regime_default_config(regime_config *cfg) {
    if (!cfg) return;
    cfg->ema_fast = 20;
    cfg->ema_slow = 50;
    cfg->slope_lookback = 5;
    cfg->min_slope = 0.0005;
    cfg->adx_period = 14;
    cfg->adx_trend = 25.0;
}

int regime_adx(const double *high, const double *low, const double *close, size_t n,
               int period, double *adx) {
    if (!high || !low || !close || !adx || period < 1 || n < 2) return -1;
    double tr_s = 0, pdm_s = 0, mdm_s = 0, adx_v = 0, dx_sum = 0;
    size_t p = (size_t)period;
    adx[0] = 0.0;
    for (size_t i = 1; i < n; i++) {
        double up = high[i] - high[i - 1];
        double dn = low[i - 1] - low[i];
        double pdm = (up > dn && up > 0) ? up : 0.0;
        double mdm = (dn > up && dn > 0) ? dn : 0.0;
        double tr = fmax(high[i] - low[i], fmax(fabs(high[i] - close[i - 1]), fabs(low[i] - close[i - 1])));
        if (i <= p) {            /* initial sums */
            tr_s += tr; pdm_s += pdm; mdm_s += mdm;
        } else {                 /* Wilder smoothing */
            tr_s = tr_s - tr_s / p + tr;
            pdm_s = pdm_s - pdm_s / p + pdm;
            mdm_s = mdm_s - mdm_s / p + mdm;
        }
        adx[i] = 0.0;
        if (i < p) continue;
        double pdi = tr_s > 0 ? 100.0 * pdm_s / tr_s : 0.0;
        double mdi = tr_s > 0 ? 100.0 * mdm_s / tr_s : 0.0;
        double dx = (pdi + mdi) > 0 ? 100.0 * fabs(pdi - mdi) / (pdi + mdi) : 0.0;
        if (i < 2 * p) {
            dx_sum += dx;
            if (i == 2 * p - 1) { adx_v = dx_sum / p; adx[i] = adx_v; }
        } else {
            adx_v = (adx_v * (p - 1) + dx) / p;
            adx[i] = adx_v;
        }
    }
    return 0;
}

int regime_classify(const double *high, const double *low, const double *close, size_t n,
                    const regime_config *cfg, regime_t *out) {
    regime_config c;
    if (cfg) c = *cfg; else regime_default_config(&c);
    if (!high || !low || !close || !out || n < 2 || c.ema_fast < 1 || c.ema_slow <= c.ema_fast ||
        c.slope_lookback < 1 || c.adx_period < 1)
        return -1;
    double *ef = malloc(n * sizeof *ef), *es = malloc(n * sizeof *es), *adx = malloc(n * sizeof *adx);
    if (!ef || !es || !adx) { free(ef); free(es); free(adx); return -1; }
    double kf = 2.0 / (c.ema_fast + 1.0), ks = 2.0 / (c.ema_slow + 1.0);
    ef[0] = es[0] = close[0];
    for (size_t i = 1; i < n; i++) {
        ef[i] = close[i] * kf + ef[i - 1] * (1 - kf);
        es[i] = close[i] * ks + es[i - 1] * (1 - ks);
    }
    regime_adx(high, low, close, n, c.adx_period, adx);
    size_t warm = (size_t)c.ema_slow;
    if (warm < 2 * (size_t)c.adx_period) warm = 2 * (size_t)c.adx_period;
    size_t lb = (size_t)c.slope_lookback;
    for (size_t i = 0; i < n; i++) {
        if (i < warm || i < lb) { out[i] = REGIME_UNKNOWN; continue; }
        double sf = (ef[i - lb] != 0) ? (ef[i] - ef[i - lb]) / (fabs(ef[i - lb]) * lb) : 0.0;
        double ss = (es[i - lb] != 0) ? (es[i] - es[i - lb]) / (fabs(es[i - lb]) * lb) : 0.0;
        int trending = adx[i] >= c.adx_trend;
        if (trending && ef[i] > es[i] && sf >= c.min_slope && ss >= c.min_slope)
            out[i] = REGIME_TREND_UP;
        else if (trending && ef[i] < es[i] && sf <= -c.min_slope && ss <= -c.min_slope)
            out[i] = REGIME_TREND_DOWN;
        else
            out[i] = REGIME_RANGE;
    }
    free(ef); free(es); free(adx);
    return 0;
}

int regime_allows_entry(regime_t regime, strategy_style style, trade_side side) {
    if (style == STRAT_TREND_FOLLOW)
        return (regime == REGIME_TREND_UP && side == SIDE_LONG) ||
               (regime == REGIME_TREND_DOWN && side == SIDE_SHORT);
    if (style == STRAT_MEAN_REVERT)
        return regime == REGIME_RANGE;
    return 0;
}

void regime_stats_reset(regime_stats *st) {
    if (!st) return;
    for (int r = 0; r < 4; r++) { st->trades[r] = 0; st->wins[r] = 0; st->net_pnl[r] = 0.0; }
}

void regime_stats_add(regime_stats *st, regime_t regime, double net_pnl) {
    if (!st || (int)regime < 0 || (int)regime > 3) return;
    st->trades[regime]++;
    if (net_pnl > 0) st->wins[regime]++;
    st->net_pnl[regime] += net_pnl;
}
