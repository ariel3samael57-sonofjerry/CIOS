double cci(double tp, double sma, double mad, int period) {
    if (mad == 0.0 || period == 0) return 0.0;
    return (tp - sma) / (0.015 * mad);
}
