double cci_filter(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    double cci = (tp - sma) / (0.015 * md);
    if (cci > 100.0 || cci < -100.0) return cci;
    return 0.0;
}
