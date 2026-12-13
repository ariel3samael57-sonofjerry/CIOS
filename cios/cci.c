#include <math.h>

static double tp(double h, double l, double c) { return (h + l + c) / 3.0; }

double cci(const double *tpv, int n, int i) {
    if (i < n-1) return 0.0;
    double sma = 0.0;
    for (int j = i-n+1; j <= i; j++) sma += tpv[j];
    sma /= n;
    double md = 0.0;
    for (int j = i-n+1; j <= i; j++) md += fabs(tpv[j] - sma);
    md /= n;
    return (tpv[i] - sma) / (0.015 * md);
}
