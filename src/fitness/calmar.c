#include "fitness.h"

double calmar_ratio(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
