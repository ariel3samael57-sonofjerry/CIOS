double fib_retrace(double high, double low, int pct) {
    double d = high - low;
    if (pct == 0) return high;
    if (pct == 236) return high - d * 0.236;
    if (pct == 382) return high - d * 0.382;
    if (pct == 500) return high - d * 0.5;
    if (pct == 618) return high - d * 0.618;
    if (pct == 786) return high - d * 0.786;
    return low;
}
