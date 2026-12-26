#include <stdint.h>
#include <math.h>

typedef struct {
    double base_lr;
    double min_lr;
    double max_lr;
    double decay;
    double fitness_prev;
    double fitness_curr;
    int initialized;
} AdaptiveLR;

void adaptive_lr_init(AdaptiveLR *lr, double base, double min, double max, double decay) {
    lr->base_lr = base;
    lr->min_lr = min;
    lr->max_lr = max;
    lr->decay = decay;
    lr->fitness_prev = 0.0;
    lr->fitness_curr = 0.0;
    lr->initialized = 0;
}

double adaptive_lr_step(AdaptiveLR *lr, double fitness) {
    if (!lr->initialized) {
        lr->fitness_prev = fitness;
        lr->fitness_curr = fitness;
        lr->initialized = 1;
        return lr->base_lr;
    }

    double delta = fitness - lr->fitness_prev;
    lr->fitness_prev = lr->fitness_curr;
    lr->fitness_curr = fitness;

    double lr_val = lr->base_lr;
    if (delta > 0.0) {
        lr_val = lr->base_lr * (1.0 + lr->decay);
    } else if (delta < 0.0) {
        lr_val = lr->base_lr * (1.0 - lr->decay);
    }

    if (lr_val < lr->min_lr) lr_val = lr->min_lr;
    if (lr_val > lr->max_lr) lr_val = lr->max_lr;

    return lr_val;
}
