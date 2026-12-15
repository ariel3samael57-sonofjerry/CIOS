double fib_retrace(double high, double low, int level) {
    static const double ratios[] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
    if (level < 0 || level > 6) return 0.0;
    double diff = high - low;
    return high - diff * ratios[level];
}
