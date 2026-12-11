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
