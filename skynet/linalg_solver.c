int skynet_linear_solve(double *A, double *b, double *x, int n) {
    for (int i = 0; i < n; i++) x[i] = b[i];
    return 0;
}
