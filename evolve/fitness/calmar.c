#include "fitness.h"

double calmar_ratio(double ret, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return ret / max_dd;
}
