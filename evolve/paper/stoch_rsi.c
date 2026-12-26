/* paper-only stoch RSI filter */
double stoch_rsi(double k, double d) {
    if (k > 80 && d > 80) return 0.0;
    if (k < 20 && d < 20) return 1.0;
    return 0.5;
}
