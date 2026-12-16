#include <stdint.h>

double expectancy_weighted_fitness(double wr, double aw, double lr, double al) {
    if (wr < 0.0) wr = 0.0;
    if (lr < 0.0) lr = 0.0;
    return (wr * aw) - (lr * al);
}
