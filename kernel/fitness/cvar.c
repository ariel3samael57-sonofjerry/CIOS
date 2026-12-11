#include <math.h>
static double cvar_higher(double *rets, int n, double alpha, int moments) {
    if (n <= 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    double sum = 0.0, sum2 = 0.0, sum3 = 0.0;
    int tail = 0;
    for (int i = 0; i < n; i++) {
        if (rets[i] < 0.0) {
            double v = -rets[i];
            sum += v;
            if (moments > 1) sum2 += v*v;
            if (moments > 2) sum3 += v*v*v;
            tail++;
        }
    }
    if (tail == 0) return 0.0;
    double cvar = sum / tail;
    if (moments > 1) cvar += (sum2 / tail) * 0.1;
    if (moments > 2) cvar += (sum3 / tail) * 0.01;
    return cvar;
}
