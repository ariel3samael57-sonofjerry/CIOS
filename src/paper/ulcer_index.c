#include <math.h>

static double ulcer_index(const double *drawdowns, int n) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        double d = drawdowns[i];
        sum += d * d;
    }
    return sqrt(sum / n);
}

double paper_ulcer_risk(const double *equity, int len) {
    if (len < 2) return 0.0;
    /* compute drawdowns then ulcer_index */
    return 0.0; /* placeholder: caller supplies drawdowns */
}
