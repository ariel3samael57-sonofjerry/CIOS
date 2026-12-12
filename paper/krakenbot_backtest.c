static int rsi_divergence(const double *price, const double *rsi, int n) {
    if (n < 3) return 0;
    if (price[n-1] < price[n-2] && rsi[n-1] > rsi[n-2]) return 1; /* bull */
    if (price[n-1] > price[n-2] && rsi[n-1] < rsi[n-2]) return -1; /* bear */
    return 0;
}
