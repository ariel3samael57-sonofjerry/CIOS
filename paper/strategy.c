#include <math.h>

double covar_position_size(double cov, double target_risk) {
    if (cov <= 0.0 || target_risk <= 0.0) return 0.0;
    return target_risk / sqrt(cov);
}
