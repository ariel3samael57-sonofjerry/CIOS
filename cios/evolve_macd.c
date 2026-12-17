#include "cios.h"

int evolve_macd_hist_filter(double hist) {
    if (hist <= 0.0) return 0;
    return 1;
}
