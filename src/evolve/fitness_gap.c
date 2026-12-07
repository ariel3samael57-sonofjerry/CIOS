#include "cios_kernel.h"

double fitness_overnight_gap_penalty(double gap_risk) {
    if (gap_risk > 0.05) return -10.0;
    return 0.0;
}
