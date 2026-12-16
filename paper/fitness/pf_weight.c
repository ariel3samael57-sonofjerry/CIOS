#include <stdint.h>

double pf_weighted_fitness(double profit, double loss, double base) {
    if (loss <= 0.0) return base * 2.0;
    double pf = profit / loss;
    return base * (pf > 1.0 ? pf : 1.0);
}
