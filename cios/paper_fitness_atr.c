double paper_atr_percentile(double *atr, size_t n, double current) {
    if (!atr || n == 0) return 0.0;
    size_t below = 0;
    for (size_t i = 0; i < n; i++) if (atr[i] < current) below++;
    return (double)below / (double)n;
}
