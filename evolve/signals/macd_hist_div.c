int macd_hist_divergence(const double *price, const double *hist, size_t n) {
    if (n < 4) return 0;
    int bull = (price[n-1] > price[n-2]) && (hist[n-1] < hist[n-2]) &&
               (price[n-2] > price[n-3]) && (hist[n-2] < hist[n-3]);
    int bear = (price[n-1] < price[n-2]) && (hist[n-1] > hist[n-2]) &&
               (price[n-2] < price[n-3]) && (hist[n-2] > hist[n-3]);
    return bull ? 1 : bear ? -1 : 0;
}
