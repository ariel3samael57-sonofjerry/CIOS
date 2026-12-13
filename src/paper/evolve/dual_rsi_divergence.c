int dual_rsi_divergence(int tf1_rsi, int tf2_rsi, int tf1_price, int tf2_price) {
    if (tf1_rsi > 70 && tf2_rsi < 30 && tf1_price < tf2_price) return 1;
    if (tf1_rsi < 30 && tf2_rsi > 70 && tf1_price > tf2_price) return -1;
    return 0;
}
