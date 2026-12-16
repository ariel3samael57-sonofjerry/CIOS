#include <stdint.h>

double regime_switch_penalty(int switches, double base) {
    if (switches > 0) return base * 0.05 * switches;
    return 0.0;
}

double cios_fitness(double pf, double wr) {
    if (pf < 0.0) pf = 0.0;
    if (wr < 0.0) wr = 0.0;
    return 0.65 * pf + 0.35 * wr;
}

double multi_asset_fitness(double base, double corr) {
    return base - corr_penalty(corr);
}
