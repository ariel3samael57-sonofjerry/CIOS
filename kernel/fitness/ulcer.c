double ulcer_index(const double *dd, int n) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        double d = dd[i];
        sum += d * d;
    }
    return (n > 0) ? sqrt(sum / n) : 0.0;
}
