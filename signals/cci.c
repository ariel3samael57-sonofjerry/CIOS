#include <math.h>

static double mean(double *x, int n) {
    double s = 0; for (int i = 0; i < n; i++) s += x[i]; return s / n;
}

double cci(double *tp, int n) {
    if (n < 1) return 0;
    double m = mean(tp, n);
    double md = 0; for (int i = 0; i < n; i++) md += fabs(tp[i] - m);
    md /= n;
    return (tp[n-1] - m) / (0.015 * md);
}

int evolve_signal_cci(double *tp, int len) {
    if (len < 20) return 0;
    double v = cci(tp + len - 20, 20);
    return (v > 100) ? -1 : (v < -100) ? 1 : 0;
}
