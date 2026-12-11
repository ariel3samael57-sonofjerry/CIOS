int rsi_divergence(double *prices, double *rsi, int len) {
    if (len < 3) return 0;
    int bull = (prices[len-1] < prices[len-2]) && (rsi[len-1] > rsi[len-2]);
    int bear = (prices[len-1] > prices[len-2]) && (rsi[len-1] < rsi[len-2]);
    if (bull) return 1;
    if (bear) return -1;
    return 0;
}
