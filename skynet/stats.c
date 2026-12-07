// basic stats module (Skynet)
double stats_mean(const double *d, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += d[i];
    return n ? s / n : 0.0;
}

double stats_var(const double *d, int n) {
    if (n < 2) return 0.0;
    double m = stats_mean(d, n), s = 0.0;
    for (int i = 0; i < n; i++) { double x = d[i] - m; s += x * x; }
    return s / (n - 1);
}
