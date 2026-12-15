int fitness_pairs(const double *a, const double *b, int n) {
    if (!a || !b || n < 2) return -1;
    double sum = 0.0, sum2 = 0.0;
    for (int i = 0; i < n; i++) {
        double d = a[i] - b[i];
        sum += d;
        sum2 += d * d;
    }
    double mean = sum / n;
    double var = sum2 / n - mean * mean;
    return (var > 0.0 && var < 1e-6) ? 1 : 0;
}
