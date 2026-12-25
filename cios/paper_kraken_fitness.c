#include <math.h>
#include <stdint.h>

typedef struct {
    double sharpe;
    double max_drawdown;
    double profit;
} fitness_metrics_t;

static double clamp01(double x) {
    if (x < 0.0) return 0.0;
    if (x > 1.0) return 1.0;
    return x;
}

double fitness_compute(const fitness_metrics_t *m) {
    if (!m) return 0.0;

    double s = clamp01(m->sharpe / 3.0);
    double d = clamp01(1.0 - (m->max_drawdown / 0.25));
    double p = clamp01(m->profit / 1.0);

    return 0.4 * s + 0.3 * d + 0.3 * p;
}

int fitness_test(void) {
    fitness_metrics_t m1 = { .sharpe = 3.0, .max_drawdown = 0.0, .profit = 1.0 };
    if (fitness_compute(&m1) < 1.0) return 1;

    fitness_metrics_t m2 = { .sharpe = 0.0, .max_drawdown = 0.25, .profit = 0.0 };
    if (fitness_compute(&m2) > 0.0) return 1;

    fitness_metrics_t m3 = { .sharpe = 1.5, .max_drawdown = 0.125, .profit = 0.5 };
    double expected = 0.4 * 0.5 + 0.3 * 0.5 + 0.3 * 0.5;
    if (fabs(fitness_compute(&m3) - expected) > 1e-9) return 1;

    if (fitness_compute(NULL) != 0.0) return 1;

    return 0;
}

int main(void) {
    return fitness_test();
}
