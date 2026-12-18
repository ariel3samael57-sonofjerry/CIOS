#include <math.h>
static double cci(const double *tp, int n, int period) {
    if (n < period) return 0.0;
    double sma = 0.0, md = 0.0;
    for (int i = n - period; i < n; i++) sma += tp[i];
    sma /= period;
    for (int i = n - period; i < n; i++) md += fabs(tp[i] - sma);
    md /= period;
    return (tp[n-1] - sma) / (0.015 * md);
}
double krakenbot_evolve_fitness_cci(const double *closes, int len) {
    if (len < 20) return 0.0;
    double tp[256];
    for (int i = 0; i < len && i < 256; i++) tp[i] = closes[i];
    return cci(tp, len, 20);
}
