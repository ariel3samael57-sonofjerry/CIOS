#include "regime.h"

int regime_adx_filter(double adx, double threshold) {
    if (adx < threshold) return 0;
    return 1;
}

int regime_paper_detect(double adx) {
    return regime_adx_filter(adx, 25.0);
}
