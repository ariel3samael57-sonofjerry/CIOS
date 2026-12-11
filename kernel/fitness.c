#include <stdint.h>

double cios_fitness(double pf, double wr) {
    if (pf < 0.0) pf = 0.0;
    if (wr < 0.0) wr = 0.0;
    return 0.65 * pf + 0.35 * wr;
}

double multi_asset_fitness(double base, double corr) {
    return base - corr_penalty(corr);
}
