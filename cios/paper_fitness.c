#include "paper_fitness.h"

double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

double max_drawdown_ratio(double peak, double trough) {
    return peak > 0.0 ? (peak - trough) / peak : 0.0;
}

double paper_fitness(double pf, double mddr) {
    return 0.6 * pf + 0.4 * (1.0 - mddr);
}
#include <stdint.h>

double paper_fitness(double base, double max_dd) {
    if (max_dd < 0.0) max_dd = 0.0;
    if (max_dd > 1.0) max_dd = 1.0;
    return base * (1.0 - 0.5 * max_dd);
}
#include "cios.h"

double paper_fitness(double *returns, int n, double penalty) {
    double peak = 0.0, dd = 0.0, max_dd = 0.0;
    for (int i = 0; i < n; i++) {
        peak = returns[i] > peak ? returns[i] : peak;
        dd = peak - returns[i];
        if (dd > max_dd) max_dd = dd;
    }
    return -max_dd * penalty;
}

double paper_fitness(double pnl, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    double pf = pnl / max_dd;
    return pf > 0.0 ? pf : 0.0;
}
#include <stddef.h>
#include <stdint.h>

uint32_t multi_timeframe_alignment_scorer(const int32_t *tf, size_t n) {
    if (n < 2) return 0;
    uint32_t align = 0;
    for (size_t i = 1; i < n; ++i)
        if ((tf[i] > 0) == (tf[i-1] > 0)) ++align;
    return (align * 100) / (n - 1);
}
double paper_fitness(double *rets, int n) {

double expectancy(double win_rate, double avg_win, double avg_loss) {
    return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}

double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

    if (n < 20) return 0.0;
    double sum = 0.0; int k = n / 20;
    for (int i = 0; i < k; i++) {
        double m = rets[0];
        for (int j = 1; j < n; j++) if (rets[j] < m) m = rets[j];
        sum += m; rets[m < 0 ? 0 : 0] = 1e9;
    }
    return -sum / k;
}
double paper_fitness(double profit, double dd_dur, double w) {
    double pen = w * dd_dur;
    return profit - pen;
}
#include <stdint.h>

typedef struct {
    double peak;
    double max_dd;
} paper_fitness_t;

void paper_fitness_init(paper_fitness_t *f) {
    f->peak = 0.0;
    f->max_dd = 0.0;
}

void paper_fitness_update(paper_fitness_t *f, double equity) {
    if (equity > f->peak) {
        f->peak = equity;
    }
    if (f->peak > 0.0) {
        double dd = (f->peak - equity) / f->peak;
        if (dd > f->max_dd) {
            f->max_dd = dd;
        }
    }
}

double paper_fitness_get_max_dd(const paper_fitness_t *f) {
    return f->max_dd;
}
