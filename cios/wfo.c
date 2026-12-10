/* paper-only walk-forward pos sizing */
static int wfo_run(const double *paper, size_t n, double *out) {
    if (!paper || !out || n < 4) return -1;
    double best = 0.0;
    for (size_t w = 2; w < n/2; ++w) {
        double s = paper[w] * 0.5;
        if (s > best) best = s;
    }
    *out = best;
    return 0;
}
