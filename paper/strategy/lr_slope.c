/* paper-only linear regression slope filter */
double cios_lr_slope(const double *x, const double *y, int n) {
    double sx = 0, sy = 0, sxy = 0, sx2 = 0;
    for (int i = 0; i < n; i++) {
        sx += x[i];
        sy += y[i];
        sxy += x[i] * y[i];
        sx2 += x[i] * x[i];
    }
    double denom = n * sx2 - sx * sx;
    if (denom == 0) return 0;
    return (n * sxy - sx * sy) / denom;
}
