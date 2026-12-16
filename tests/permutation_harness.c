#include <stdint.h>

/* paper-only Monte Carlo permutation test harness */
int run_permutation_test(uint64_t *returns, int n, int perms, double *pval) {
    if (!returns || n < 2 || perms < 1 || !pval) return -1;
    double orig = 0.0;
    for (int i = 0; i < n; i++) orig += returns[i];
    int better = 0;
    for (int p = 0; p < perms; p++) {
        double s = 0.0;
        for (int i = 0; i < n; i++) {
            uint64_t r = returns[(i + p) % n];
            s += (double)r;
        }
        if (s >= orig) better++;
    }
    *pval = (double)better / (double)perms;
    return 0;
}
