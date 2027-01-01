#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double base_rate;
    double min_rate;
    double max_rate;
    double current_rate;
    double fitness_prev;
    double fitness_curr;
    bool has_prev;
} AdaptiveLR;

void adaptive_lr_init(AdaptiveLR *lr, double base, double min_r, double max_r) {
    lr->base_rate = base;
    lr->min_rate = min_r;
    lr->max_rate = max_r;
    lr->current_rate = base;
    lr->fitness_prev = 0.0;
    lr->fitness_curr = 0.0;
    lr->has_prev = false;
}

double adaptive_lr_update(AdaptiveLR *lr, double new_fitness) {
    if (!lr->has_prev) {
        lr->fitness_prev = new_fitness;
        lr->fitness_curr = new_fitness;
        lr->has_prev = true;
        return lr->current_rate;
    }

    double delta = new_fitness - lr->fitness_prev;
    lr->fitness_prev = lr->fitness_curr;
    lr->fitness_curr = new_fitness;

    if (delta > 0.0) {
        lr->current_rate *= 1.1;
    } else if (delta < 0.0) {
        lr->current_rate *= 0.9;
    }

    if (lr->current_rate > lr->max_rate) lr->current_rate = lr->max_rate;
    if (lr->current_rate < lr->min_rate) lr->current_rate = lr->min_rate;

    return lr->current_rate;
}
