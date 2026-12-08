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
