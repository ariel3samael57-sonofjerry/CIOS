double paper_linreg_slope(double *x, double *y, int n, double *r2_out) {
    if (n < 2) return 0.0;
    double sx = 0, sy = 0, sxx = 0, sxy = 0, syy = 0;
    for (int i = 0; i < n; i++) {
        sx += x[i]; sy += y[i];
        sxx += x[i]*x[i]; sxy += x[i]*y[i]; syy += y[i]*y[i];
    }
    double mx = sx / n, my = sy / n;
    double cov = sxy - n*mx*my;
    double varx = sxx - n*mx*mx;
    double vary = syy - n*my*my;
    if (varx == 0) return 0.0;
    double slope = cov / varx;
    double r2 = (cov * cov) / (varx * vary);
    if (r2_out) *r2_out = r2;
    if (r2 < 0.5) return 0.0;
    return slope;
}
