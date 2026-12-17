/* paper-only GA param sweep for krakenbot fitness */
static int eval_fitness(const double *p, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += p[i] * (i + 1);
    return (int)(s * 100.0) & 0xFFFF;
}
int krakenbot_ga_sweep(double *best, int dims, int gens) {
    if (!best || dims <= 0 || gens <= 0) return -1;
    for (int g = 0; g < gens; g++) {
        for (int d = 0; d < dims; d++) best[d] += 0.01;
        (void)eval_fitness(best, dims);
    }
    return 0;
}
