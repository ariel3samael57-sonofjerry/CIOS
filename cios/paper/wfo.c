#include "wfo.h"

int wfo_expand(const double *rets, int n, int minw, double *out) {
    if (!rets || n < minw || !out) return -1;
    for (int w = minw; w <= n; ++w) {
        double s = 0.0;
        for (int i = 0; i < w; ++i) s += rets[i];
        out[w - minw] = s / w;
    }
    return n - minw + 1;
}
