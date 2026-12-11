double omega_ratio(double *returns, int n, double threshold) {
    double gain = 0.0, loss = 0.0;
    for (int i = 0; i < n; i++) {
        double d = returns[i] - threshold;
        if (d > 0.0) gain += d;
        else loss -= d;
    }
    return loss > 0.0 ? gain / loss : 0.0;
}
#include <math.h>

static double calmar_sortino(double ret, double mdd, double downside_dev) {
    if (mdd <= 0.0 || downside_dev <= 0.0) return 0.0;
    double calmar = ret / mdd;
    double sortino = ret / downside_dev;
    return (calmar + sortino) * 0.5;
}
