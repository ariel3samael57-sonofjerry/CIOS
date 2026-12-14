double skynet_vec_dot(const double *a, const double *b, int len) {
    double s = 0.0;
    for (int i = 0; i < len; i++) {
        s += a[i] * b[i];
    }
    return s;
}
