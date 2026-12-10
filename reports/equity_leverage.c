void equity_curve_compare(double *returns, int n, int max_lev) {
    double eq = 1.0;
    for (int l = 1; l <= max_lev; l++) {
        eq = 1.0;
        for (int i = 0; i < n; i++) {
            double r = returns[i] * l;
            if (r < -1.0) r = -1.0;
            eq *= (1.0 + r);
        }
    }
}
