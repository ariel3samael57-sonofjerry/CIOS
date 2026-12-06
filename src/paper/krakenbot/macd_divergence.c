#include <math.h>
#include <stdlib.h>
#include "macd_divergence.h"

void macd_div_default_config(macd_div_config *cfg) {
    if (!cfg) return;
    cfg->fast = 12;
    cfg->slow = 26;
    cfg->signal = 9;
    cfg->pivot_span = 3;
    cfg->max_gap = 60;
    cfg->min_price_move = 0.002;
}

static void ema(const double *x, size_t n, int period, double *out) {
    double k = 2.0 / ((double)period + 1.0);
    out[0] = x[0];
    for (size_t i = 1; i < n; i++) out[i] = x[i] * k + out[i - 1] * (1.0 - k);
}

int macd_compute(const double *close, size_t n, int fast, int slow, int signal,
                 double *macd, double *sig, double *hist) {
    if (!close || fast <= 0 || slow <= 0 || signal <= 0 || fast >= slow || n < (size_t)slow)
        return -1;
    double *ef = calloc(n, sizeof *ef), *es = calloc(n, sizeof *es);
    double *m = calloc(n, sizeof *m), *s = calloc(n, sizeof *s);
    if (!ef || !es || !m || !s) { free(ef); free(es); free(m); free(s); return -1; }
    ema(close, n, fast, ef);
    ema(close, n, slow, es);
    for (size_t i = 0; i < n; i++) m[i] = ef[i] - es[i];
    ema(m, n, signal, s);
    for (size_t i = 0; i < n; i++) {
        if (macd) macd[i] = m[i];
        if (sig) sig[i] = s[i];
        if (hist) hist[i] = m[i] - s[i];
    }
    free(ef); free(es); free(m); free(s);
    return 0;
}

/* 1 = swing low, 2 = swing high, 0 = neither (strict on the left, >= on the right). */
static int pivot_type(const double *p, size_t i, int span) {
    int low = 1, high = 1;
    for (int k = 1; k <= span; k++) {
        if (!(p[i] < p[i - k]) || !(p[i] <= p[i + k])) low = 0;
        if (!(p[i] > p[i - k]) || !(p[i] >= p[i + k])) high = 0;
    }
    return low ? 1 : (high ? 2 : 0);
}

int macd_divergence_detect(const double *close, size_t n, const macd_div_config *cfg,
                           macd_div_event *events, size_t max_events) {
    macd_div_config c;
    if (cfg) c = *cfg; else macd_div_default_config(&c);
    if (!close || (!events && max_events) || c.pivot_span < 1 || c.max_gap < 1 || c.min_price_move < 0)
        return -1;
    double *m = malloc((n ? n : 1) * sizeof *m);
    if (!m) return -1;
    if (macd_compute(close, n, c.fast, c.slow, c.signal, m, NULL, NULL) != 0) { free(m); return -1; }

    size_t span = (size_t)c.pivot_span;
    size_t warm = (size_t)c.slow;          /* skip pivots before MACD has warmed up */
    long last_low = -1, last_high = -1;
    int count = 0;
    for (size_t i = (warm > span ? warm : span); i + span < n; i++) {
        int t = pivot_type(close, i, c.pivot_span);
        if (!t) continue;
        long *last = (t == 1) ? &last_low : &last_high;
        if (*last >= 0 && i - (size_t)*last <= (size_t)c.max_gap) {
            size_t j = (size_t)*last;
            double move = fabs(close[i] - close[j]) / fabs(close[j]);
            int bull = (t == 1) && close[i] < close[j] && m[i] > m[j];
            int bear = (t == 2) && close[i] > close[j] && m[i] < m[j];
            if ((bull || bear) && move >= c.min_price_move) {
                if ((size_t)count < max_events) {
                    macd_div_event *e = &events[count];
                    e->kind = bull ? MACD_DIV_BULLISH : MACD_DIV_BEARISH;
                    e->prev_pivot = j;
                    e->pivot = i;
                    e->confirm_at = i + span;
                    e->price_prev = close[j];
                    e->price_now = close[i];
                    e->macd_prev = m[j];
                    e->macd_now = m[i];
                }
                count++;
            }
        }
        *last = (long)i;
    }
    free(m);
    return count > (int)max_events ? (int)max_events : count;
}

macd_div_kind macd_divergence_signal_at(const macd_div_event *events, int count,
                                        size_t t, size_t within) {
    if (!events || count <= 0) return MACD_DIV_NONE;
    for (int k = count - 1; k >= 0; k--) {
        size_t ca = events[k].confirm_at;
        if (ca > t) continue;
        return (t - ca < within) ? events[k].kind : MACD_DIV_NONE;
    }
    return MACD_DIV_NONE;
}
