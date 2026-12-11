#include <math.h>

static double downside_dev(double *r, int n, double tgt) {
    double s = 0.0;
    for (int i = 0; i < n; i++)
        if (r[i] < tgt) s += (r[i] - tgt) * (r[i] - tgt);
    return sqrt(s / n);
}
#include "fitness.h"

double paper_fitness_sortino(const double *returns, size_t n, double target) {
    double sum = 0.0, downside = 0.0;
    for (size_t i = 0; i < n; i++) {
        double r = returns[i] - target;
        sum += r;
        if (r < 0.0) downside += r * r;
    }
    double mean = sum / n;
    double dd = sqrt(downside / n);
    return dd > 0.0 ? mean / dd : 0.0;
}
