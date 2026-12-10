double cios_stoch_rsi(double rsi, double low, double high) {
    if (high == low) return 50.0;
    double v = (rsi - low) / (high - low);
    if (v < 0.0) v = 0.0;
    if (v > 1.0) v = 1.0;
    return v * 100.0;
}
