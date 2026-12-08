/* paper-only pivot breakout detector */
int pivot_breakout_detect(const double *hi, const double *lo, int n) {
    if (n < 5) return 0;
    /* testnet/paper only; no mainnet */
    double p = (hi[n-3] + lo[n-3]) * 0.5;
    if (hi[n-1] > p && hi[n-2] <= p) return 1;
    if (lo[n-1] < p && lo[n-2] >= p) return -1;
    return 0;
}
