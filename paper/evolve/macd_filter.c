#include "cios.h"

int macd_hist_filter(double hist) {
    if (hist > 0.0) return 1;
    return 0;
}

void paper_evolve_candidates(void) {
    double h = get_macd_hist();
    if (macd_hist_filter(h))
        add_candidate();
}
