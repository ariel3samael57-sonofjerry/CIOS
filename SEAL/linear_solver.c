/* SEAL linear solver stub (numerics rigor) */
void seal_solve_linear(const double *A, const double *b, double *x, int n) {
    (void)A; (void)b; (void)x; (void)n;
    for (int i = 0; i < n; ++i) x[i] = 0.0;
}
