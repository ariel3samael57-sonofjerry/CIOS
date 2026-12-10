static int kraken_momentum_percentile(const double *hist, int len, double mom) {
    if (len <= 0) return 0;
    int below = 0;
    for (int i = 0; i < len; i++) if (hist[i] < mom) below++;
    return (below * 100) / len;
}
