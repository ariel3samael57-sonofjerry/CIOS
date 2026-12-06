#include <math.h>
#include <stdio.h>
#include "mtf_align.h"

static int64_t bucket_of(int64_t t, int64_t tf) {
    int64_t b = t / tf;
    if (t < 0 && b * tf != t) b--;   /* floor for negative timestamps */
    return b;
}

long mtf_direction(const int64_t *ts, const double *close, size_t n, int64_t tf_sec,
                   int ema_period, double tol, signed char *dir) {
    if (!ts || !close || !dir || tf_sec <= 0 || ema_period < 1 || tol < 0.0) return -1;
    double k = 2.0 / ((double)ema_period + 1.0);
    double ema = 0.0;
    long done = 0;
    signed char cur = 0;
    int64_t cb = 0;
    double last = 0.0;
    for (size_t i = 0; i < n; i++) {
        if (i && ts[i] < ts[i - 1]) return -1;
        int64_t b = bucket_of(ts[i], tf_sec);
        if (i == 0) {
            cb = b;
        } else if (b != cb) {
            /* The previous bucket closed with `last`: fold it into the EMA. */
            ema = done ? last * k + ema * (1.0 - k) : last;
            done++;
            cur = 0;
            if (done >= ema_period && ema > 0.0) {
                double rel = (last - ema) / ema;
                cur = rel > tol ? 1 : (rel < -tol ? -1 : 0);
            }
            cb = b;
        }
        last = close[i];
        dir[i] = cur;
    }
    return done;
}

int mtf_agree(const mtf_view *v, size_t i, int side, int *against) {
    int agree = 0, opp = 0;
    if (v && (side == 1 || side == -1)) {
        for (int t = 0; t < v->ntf && t < MTF_MAX_TF; t++) {
            if (!v->dir[t]) continue;
            int d = v->dir[t][i];
            if (d == side) agree++;
            else if (d == -side) opp++;
        }
    }
    if (against) *against = opp;
    return agree;
}

void mtf_report_reset(mtf_report *r) {
    if (!r) return;
    for (int b = 0; b < 3; b++) { r->trades[b] = 0; r->wins[b] = 0; r->net[b] = 0.0; }
}

int mtf_report_add(mtf_report *r, const mtf_view *v, size_t entry_bar, int side, double net_pnl) {
    if (!r || !v || v->ntf < 1 || v->ntf > MTF_MAX_TF || (side != 1 && side != -1) || !isfinite(net_pnl))
        return -1;
    int opp = 0;
    int agree = mtf_agree(v, entry_bar, side, &opp);
    mtf_bucket b = opp ? MTF_AGAINST : (agree == v->ntf ? MTF_ALIGNED : MTF_MIXED);
    r->trades[b]++;
    if (net_pnl > 0.0) r->wins[b]++;
    r->net[b] += net_pnl;
    return (int)b;
}

int mtf_report_format(const mtf_report *r, char *buf, size_t len) {
    static const char *names[3] = {"aligned", "mixed", "against"};
    if (!r || !buf || !len) return -1;
    size_t off = 0;
    int total = 0;
    for (int b = 0; b < 3; b++) {
        double wr = r->trades[b] ? 100.0 * r->wins[b] / r->trades[b] : 0.0;
        int w = snprintf(buf + off, off < len ? len - off : 0, "%s%s n=%d win=%.1f%% net=%.4f",
                         b ? " | " : "", names[b], r->trades[b], wr, r->net[b]);
        if (w < 0) return w;
        total += w;
        off = (size_t)total < len ? (size_t)total : len;
    }
    return total;
}
