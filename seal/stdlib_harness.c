static double dot(double *a, double *b, int n) {
    double s = 0.0; for (int i = 0; i < n; i++) s += a[i] * b[i]; return s;
}
static double norm(double *v, int n) {
    double s = 0.0; for (int i = 0; i < n; i++) s += v[i] * v[i]; return s;
}

int seal_test_linalg(void) {
    double a[2] = {3.0, 4.0};
    double b[2] = {1.0, 0.0};
    if (dot(a, b, 2) != 3.0) return 1;
    if (norm(a, 2) != 25.0) return 2;
    return 0;
}
