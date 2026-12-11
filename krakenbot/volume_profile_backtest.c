#include <stdint.h>

static int detect_nodes(const double *vol, int n, double *nodes) {
    int k = 0;
    for (int i = 1; i < n-1; ++i)
        if (vol[i] > vol[i-1] && vol[i] > vol[i+1])
            nodes[k++] = vol[i];
    return k;
}

int run_backtest(const double *prices, const double *volumes, int len) {
    if (len < 3) return 0;
    double nodes[64];
    int m = detect_nodes(volumes, len, nodes);
    return m > 0 ? 1 : 0;
}
