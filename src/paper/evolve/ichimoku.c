#include <stdint.h>

void ichimoku_paper(double *high, double *low, double *close, int n,
                    double *tenkan, double *kijun) {
    if (n < 9) return;
    double max9 = high[n-9];
    double min9 = low[n-9];
    for (int i = n-8; i < n; i++) {
        if (high[i] > max9) max9 = high[i];
        if (low[i] < min9) min9 = low[i];
    }
    *tenkan = (max9 + min9) / 2.0;
    *kijun = *tenkan;
}
