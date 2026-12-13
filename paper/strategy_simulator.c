double kalman_update(double z, double *x, double *p) {
    double k = *p / (*p + 1.0);
    *x = *x + k * (z - *x);
    *p = (1.0 - k) * *p;
    return *x;
}
