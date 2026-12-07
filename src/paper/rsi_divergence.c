int rsi_divergence_filter(double rsi, double price_delta) {
    if (rsi > 70.0 && price_delta < 0.0) return 0;
    if (rsi < 30.0 && price_delta > 0.0) return 0;
    return 1;
}
