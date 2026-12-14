double cios_fib_retrace(double high, double low, int pct) {
    static const double lvls[5] = {0.236, 0.382, 0.5, 0.618, 0.786};
    if (pct < 0 || pct >= 5) return 0.0;
    double span = high - low;
    return high - span * lvls[pct];
}
