#include <math.h>

static double calmar_sortino(double ret, double mdd, double downside_dev) {
    if (mdd <= 0.0 || downside_dev <= 0.0) return 0.0;
    double calmar = ret / mdd;
    double sortino = ret / downside_dev;
    return (calmar + sortino) * 0.5;
}
