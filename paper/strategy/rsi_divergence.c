int detect_rsi_divergence(const double *price, const double *rsi, int len) {
    if (len < 2) return 0;
    int price_up = price[len-1] > price[len-2];
    int rsi_up = rsi[len-1] > rsi[len-2];
    return price_up != rsi_up;
}
