#include "evolve.h"

double pivot_breakout(double h, double l, double c, double price) {
    double p = (h + l + c) / 3.0;
    if (price > p) return 1.0;
    if (price < p) return -1.0;
    return 0.0;
}
