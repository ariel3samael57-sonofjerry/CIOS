double stoch_rsi_var(double rsi, double low, double high) {
    if (high == low) return 0.5;
    double k = (rsi - low) / (high - low);
    return k * 100.0;
}
