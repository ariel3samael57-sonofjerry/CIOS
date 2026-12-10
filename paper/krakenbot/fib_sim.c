static const double fib_ratios[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void fib_retrace_sim(double high, double low, double *levels, int n) {
    if (n < 7 || high <= low) return;
    double diff = high - low;
    for (int i = 0; i < 7; i++) {
        levels[i] = high - diff * fib_ratios[i];
    }
}
