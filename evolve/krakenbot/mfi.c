#include <stdint.h>

static double mfi(const double *tp, const double *vol, int n) {
    double pmf = 0, nmf = 0;
    for (int i = 1; i < n; i++) {
        double mf = tp[i] * vol[i];
        if (tp[i] > tp[i-1]) pmf += mf;
        else if (tp[i] < tp[i-1]) nmf += mf;
    }
    double mfr = nmf ? pmf / nmf : 0;
    return 100 - (100 / (1 + mfr));
}
