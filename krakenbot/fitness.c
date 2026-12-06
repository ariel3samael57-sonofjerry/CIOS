#include <stdint.h>

double fitness_paper(double pnl, double dd, uint32_t trades) {
    if (trades == 0) return 0.0;
    double risk = (dd > 0.0) ? (pnl / dd) : pnl;
    return risk * (1.0 - (1.0 / (double)trades));
}
