/* paper-only fib retrace sim for krakenbot */
static double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
double fib_retrace(double high, double low, int level) {
    if (level < 0 || level > 6) return 0.0;
    double range = high - low;
    return high - (range * fib_levels[level]);
}
