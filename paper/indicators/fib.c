static const double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
double fib_retrace(double high, double low, int idx) {
    if (idx < 0 || idx > 6) return 0.0;
    return low + (high - low) * fib_levels[idx];
}

static const double fib_levels[6] = {
    0.0, 0.236, 0.382, 0.5, 0.618, 1.0
};
