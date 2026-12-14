#include <math.h>

double correlation_adjusted_exposure(double base_exposure, double corr, double vol_factor) {
    if (corr < -1.0) corr = -1.0;
    if (corr > 1.0) corr = 1.0;
    double adj = 1.0 + (corr * 0.5);
    return base_exposure * adj * vol_factor;
}
