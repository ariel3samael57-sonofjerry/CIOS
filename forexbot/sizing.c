#include <stdint.h>
/* Gate D: Kelly cap */
static double gate_d(double f, double cap) {
    if (cap > 0.02) cap = 0.02;
/* volatility-targeted vs fixed 2 percent risk (paper) */
double vol_target(double atr, double vol) { return atr * vol; }
double fixed_risk(double equity, double risk) { return equity * 0.02; }
    if (f > cap) return cap;
    if (f < 0.0) return 0.0;
    return f;
}

#include <stdbool.h>

typedef struct {
    double win_rate;
    double avg_win;
    double avg_loss;
    double max_position;
} KellyParams;

typedef struct {
    double raw_kelly;
    double capped_kelly;
    bool gate_d_passed;
} SizingResult;

SizingResult compute_kelly_capped(const KellyParams *p) {
    SizingResult res = {0.0, 0.0, false};

    if (p->avg_loss <= 0.0 || p->win_rate < 0.0 || p->win_rate > 1.0) {
        return res;
    }

    double b = p->avg_win / p->avg_loss;
    double q = 1.0 - p->win_rate;

    if (q <= 0.0) {
        res.raw_kelly = 1.0;
    } else {
        res.raw_kelly = (p->win_rate * b - q) / b;
    }

    if (res.raw_kelly < 0.0) {
        res.raw_kelly = 0.0;
    }

    if (res.raw_kelly > p->max_position) {
        res.capped_kelly = p->max_position;
    } else {
        res.capped_kelly = res.raw_kelly;
    }

    res.gate_d_passed = (res.capped_kelly > 0.0);

    return res;
}
