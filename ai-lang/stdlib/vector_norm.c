double vec_norm2(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}

double vec_norm(const double *v, int n) {
    return vec_norm2(v, n);
}
