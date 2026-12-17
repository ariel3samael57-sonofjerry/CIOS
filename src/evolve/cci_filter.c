double cci_filter(double tp, double sma, double md) {
    if (md <= 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
