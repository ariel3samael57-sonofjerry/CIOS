/* paper-only Monte-Carlo permutation test */
static unsigned long long rng_state = 0x123456789abcdefULL;

static unsigned int rng(void) {
    rng_state = rng_state * 6364136223846793005ULL + 1;
    return (unsigned int)(rng_state >> 32);
}

int mc_permutation_test(const double *rets, int n, int iters, double *pval) {
    if (n < 2 || iters < 1) return 0;
    double orig = 0.0;
    for (int i = 0; i < n; i++) orig += rets[i];
    int extreme = 0;
    for (int k = 0; k < iters; k++) {
        double sum = 0.0;
        for (int i = 0; i < n; i++) {
            unsigned int r = rng() % (unsigned int)n;
            sum += rets[r];
        }
        if (sum >= orig) extreme++;
    }
    *pval = (double)extreme / (double)iters;
    return 1;
}
