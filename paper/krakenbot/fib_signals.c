static double fib_levels[6] = {0.0, 0.236, 0.382, 0.5, 0.618, 1.0};

void fib_retrace(double high, double low, double *out) {
    double range = high - low;
    for (int i = 0; i < 6; i++) out[i] = high - range * fib_levels[i];
}
