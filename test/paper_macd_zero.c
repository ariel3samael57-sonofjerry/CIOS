#include "cios.h"

int paper_evolve_macd_zero_test(void) {
    double h = macd_hist(0.0, 0.0);
    if (h == 0.0) return 1;
    return 0;
}
