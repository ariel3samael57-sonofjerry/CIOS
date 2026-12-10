static double rsi_divergence_filter(double price[], double rsi[], size_t n) {
    if (n < 3) return 0.0;
    int bull = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
    int bear = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
    return bull ? 1.0 : (bear ? -1.0 : 0.0);
}
