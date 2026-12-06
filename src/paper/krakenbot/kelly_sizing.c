#include <math.h>
#include "kelly_sizing.h"

static double clampf(double v, double lo, double hi) {
    if (!(v == v)) return lo;   /* NaN -> lo */
    return v < lo ? lo : (v > hi ? hi : v);
}

double kelly_full(double p, double avg_win, double avg_loss) {
    if (!isfinite(p) || !isfinite(avg_win) || !isfinite(avg_loss)) return 0.0;
    if (!(p > 0.0 && p < 1.0) || !(avg_win > 0.0) || !(avg_loss > 0.0)) return 0.0;
    double b = avg_win / avg_loss;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}

double kelly_fractional(double p, double avg_win, double avg_loss, double fraction, double cap) {
    if (!(fraction > 0.0) || !(cap > 0.0)) return 0.0;
    return clampf(kelly_full(p, avg_win, avg_loss) * fraction, 0.0, cap);
}

double kelly_after_fees(double p, double avg_win, double avg_loss, double fee_rt,
                        double fraction, double cap) {
    if (!(fee_rt >= 0.0)) return 0.0;
    return kelly_fractional(p, avg_win - fee_rt, avg_loss + fee_rt, fraction, cap);
}

double kelly_from_trades(const double *rets, size_t n, size_t min_trades,
                         double fraction, double cap) {
    if (!rets || n == 0 || n < min_trades) return 0.0;
    size_t wins = 0, losses = 0;
    double sw = 0.0, sl = 0.0;
    for (size_t i = 0; i < n; i++) {
        double r = rets[i];
        if (!isfinite(r)) return 0.0;
        if (r > 0.0) { wins++; sw += r; }
        else if (r < 0.0) { losses++; sl -= r; }
    }
    if (!wins || !losses) return 0.0;
    double p = ((double)wins + 1.0) / ((double)n + 2.0);
    return kelly_fractional(p, sw / (double)wins, sl / (double)losses, fraction, cap);
}

double kelly_continuous(double mu, double sigma, double fraction, double cap) {
    if (!isfinite(mu) || !isfinite(sigma) || !(sigma > 0.0) || !(fraction > 0.0) || !(cap > 0.0))
        return 0.0;
    return clampf(mu / (sigma * sigma) * fraction, 0.0, cap);
}

double kelly_position_notional(double equity, double kelly_frac, double max_pos_frac) {
    if (!(equity > 0.0) || !(kelly_frac > 0.0) || !(max_pos_frac > 0.0)) return 0.0;
    double f = kelly_frac < max_pos_frac ? kelly_frac : max_pos_frac;
    return equity * f;
}
