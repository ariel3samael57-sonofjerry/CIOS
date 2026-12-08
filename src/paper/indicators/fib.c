void fib_retrace(double high, double low, double *levels) {
    double d = high - low;
    levels[0] = high;
    levels[1] = high - 0.236 * d;
    levels[2] = high - 0.382 * d;
    levels[3] = high - 0.5 * d;
    levels[4] = high - 0.618 * d;
    levels[5] = low;
}
