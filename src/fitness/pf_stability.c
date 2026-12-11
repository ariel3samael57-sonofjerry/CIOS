#include "fitness.h"

double pf_stability(double profit_factor) {
    if (profit_factor <= 0.0) return 0.0;
    return (profit_factor - 1.0) / (profit_factor + 1.0);
}
