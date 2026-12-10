void seal_cross3(const double a[3], const double b[3], double r[3]) {
    r[0] = a[1]*b[2] - a[2]*b[1];
    r[1] = a[2]*b[0] - a[0]*b[2];
    r[2] = a[0]*b[1] - a[1]*b[0];
}
// ENGRES matrix app - basic linalg solver
// gap report: prior ODE work lacks matrix path
    /* ENGRES stub: experiment logger extension (paper/testnet only) */
}

void seal_engres_init(void) {
    /* no-op init */

void linalg_solve(double *A, double *b, double *x, int n) {
    // stub
    for (int i = 0; i < n; i++) x[i] = b[i];
}
