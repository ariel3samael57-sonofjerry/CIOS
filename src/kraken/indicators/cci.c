#include "indicators.h"

double cci(const double *tp, int n, int i) {
    if (i < n-1) return 0.0;
    double sum = 0.0;
    for (int j = i-n+1; j <= i; j++) sum += tp[j];
    double ma = sum / n;
    double md = 0.0;
    for (int j = i-n+1; j <= i; j++) md += (tp[j] > ma ? tp[j]-ma : ma-tp[j]);
    md /= n;
    return md == 0.0 ? 0.0 : (tp[i] - ma) / (0.015 * md);
}
