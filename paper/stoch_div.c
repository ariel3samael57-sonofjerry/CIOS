int detect_stoch_divergence(double k, double d, double price_change) {
    static double prev_k = 50.0;
    static double prev_price = 0.0;
    int div = 0;
    if (k > 80.0 && prev_k < 20.0 && price_change < 0.0) div = 1;
    if (k < 20.0 && prev_k > 80.0 && price_change > 0.0) div = -1;
    prev_k = k;
    prev_price = price_change;
    return div;
}
