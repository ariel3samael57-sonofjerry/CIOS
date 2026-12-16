int rsi_divergence_filter(double rsi, double price_delta) {
static int32_t rsi_div_backtest(const int32_t *prices, int32_t len, int32_t period) {
    if (len < period + 2) return 0;
    int32_t gains = 0, losses = 0;
    for (int32_t i = 1; i <= period; i++) {
        int32_t d = prices[i] - prices[i-1];
        if (d > 0) gains += d; else losses -= d;
    }
    int32_t avg_g = gains / period, avg_l = losses / period;
    int32_t rsi = 100 - (100 / (1 + (avg_g / (avg_l ? avg_l : 1))));
    int32_t div = 0;
    for (int32_t i = period + 1; i < len; i++) {
        if ((prices[i] > prices[i-1]) && (rsi < 30)) div++;
        if ((prices[i] < prices[i-1]) && (rsi > 70)) div--;
    }
    return div;
}
    if (rsi > 70.0 && price_delta < 0.0) return 0;
    if (rsi < 30.0 && price_delta > 0.0) return 0;
    return 1;
}
