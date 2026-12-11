#include <math.h>

double calmar_sortino_hybrid(const double *rets, int n, double rf) {
    if (n <= 0) return 0.0;
    double sum = 0.0, dd = 0.0, peak = 0.0, mdd = 0.0, dsum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += rets[i] - rf;
        peak = fmax(peak, sum);
        double d = peak - sum;
        mdd = fmax(mdd, d);
        if (rets[i] < rf) dsum += (rets[i] - rf) * (rets[i] - rf);
    }
    double cal = (mdd > 0.0) ? sum / mdd : 0.0;
    double sor = (dsum > 0.0) ? sum / sqrt(dsum / n) : 0.0;
    return 0.5 * (cal + sor);
}
