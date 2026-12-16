void fib_retrace(double high, double low, double levels[7]) {
	double d = high - low;
	levels[0] = high;
	levels[1] = high - d * 0.236;
	levels[2] = high - d * 0.382;
	levels[3] = high - d * 0.5;
	levels[4] = high - d * 0.618;
	levels[5] = high - d * 0.786;
	levels[6] = low;
}

static const double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
double fib_retrace(double high, double low, int idx) {
void fib_retrace(double high, double low, double *levels, int n) {
    static const double ratios[] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
    double diff = high - low;
    for (int i = 0; i < n && i < 7; i++) {
        levels[i] = high - diff * ratios[i];
    }
}

    if (idx < 0 || idx > 6) return 0.0;
    return low + (high - low) * fib_levels[idx];
}

static const double fib_levels[6] = {
    0.0, 0.236, 0.382, 0.5, 0.618, 1.0
};
