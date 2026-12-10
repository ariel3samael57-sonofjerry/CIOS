double cios_fitness_r2(const double *y, const double *pred, int n) {
    double mean = 0.0, ss_res = 0.0, ss_tot = 0.0;
    for (int i = 0; i < n; i++) mean += y[i];
    mean /= n;
    for (int i = 0; i < n; i++) {
        double d = y[i] - pred[i];
        ss_res += d * d;
        double t = y[i] - mean;
        ss_tot += t * t;
    }
    return (ss_tot > 0.0) ? (1.0 - ss_res / ss_tot) : 0.0;
}
