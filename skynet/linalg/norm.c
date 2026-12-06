double vec_norm2(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}

int norm_test(void) {
    double v[3] = {3.0, 4.0, 0.0};
    return vec_norm2(v, 3) == 25.0;
}
