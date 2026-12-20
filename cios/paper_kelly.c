#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double win_rate;
    double win_amount;
    double loss_amount;
} PaperKellyParams;

typedef struct {
    double fraction;
    bool valid;
} PaperKellyResult;

static double clamp_double(double v, double lo, double hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

PaperKellyResult paper_kelly_size(const PaperKellyParams *p) {
    PaperKellyResult r = {0.0, false};
    if (!p) return r;
    if (p->win_rate < 0.0 || p->win_rate > 1.0) return r;
    if (p->win_amount <= 0.0 || p->loss_amount <= 0.0) return r;

    double b = p->win_amount / p->loss_amount;
    double q = 1.0 - p->win_rate;
    if (q <= 0.0) return r;

    double f = (b * p->win_rate - q) / b;
    if (f < 0.0) f = 0.0;
    if (f > 1.0) f = 1.0;

    r.fraction = clamp_double(f, 0.0, 1.0);
    r.valid = true;
    return r;
}

int paper_kelly_test(void) {
    PaperKellyParams p = {0.55, 100.0, 50.0};
    PaperKellyResult r = paper_kelly_size(&p);
    if (!r.valid) return 1;
    if (r.fraction < 0.1 || r.fraction > 0.2) return 1;
    return 0;
}
