#include <math.h>
#include <stdbool.h>

typedef struct {
    double win_rate;
    double avg_win;
    double avg_loss;
} KellyParams;

double kelly_fraction(const KellyParams *p) {
    if (!p) return 0.0;
    if (p->win_rate <= 0.0 || p->win_rate >= 1.0) return 0.0;
    if (p->avg_win <= 0.0 || p->avg_loss <= 0.0) return 0.0;

    double b = p->avg_win / p->avg_loss;
    double q = 1.0 - p->win_rate;
    double f = (b * p->win_rate - q) / b;

    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}

double kelly_position_size(const KellyParams *p, double bankroll, double max_fraction) {
    if (!p || bankroll <= 0.0) return 0.0;
    if (max_fraction <= 0.0 || max_fraction > 1.0) max_fraction = 0.25;

    double f = kelly_fraction(p);
    if (f > max_fraction) f = max_fraction;

    return bankroll * f;
}

bool kelly_is_valid(const KellyParams *p) {
    if (!p) return false;
    if (p->win_rate < 0.0 || p->win_rate > 1.0) return false;
    if (p->avg_win < 0.0 || p->avg_loss < 0.0) return false;
    return true;
}

double kelly_expected_value(const KellyParams *p) {
    if (!kelly_is_valid(p)) return 0.0;
    return p->win_rate * p->avg_win - (1.0 - p->win_rate) * p->avg_loss;
}

double kelly_sharpe_ratio(const KellyParams *p) {
    if (!kelly_is_valid(p)) return 0.0;
    double ev = kelly_expected_value(p);
    double variance = p->win_rate * p->avg_win * p->avg_win + (1.0 - p->win_rate) * p->avg_loss * p->avg_loss;
    double std_dev = sqrt(variance);
    if (std_dev <= 0.0) return 0.0;
    return ev / std_dev;
}
