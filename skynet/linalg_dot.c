double skynet_linalg_dot(const double *a, const double *b, unsigned long n) {
    double s = 0.0;
    for (unsigned long i = 0; i < n; ++i)
        s += a[i] * b[i];
    return s;
}
double cios_dot(const double *a, const double *b, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

int cios_dot_test(void) {
    double a[3] = {1.0, 2.0, 3.0};
    double b[3] = {4.0, 5.0, 6.0};
    double r = cios_dot(a, b, 3);
    return (r == 32.0) ? 0 : 1;
}
