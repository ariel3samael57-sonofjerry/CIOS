static double max_dd(const double *equity, int n) {
    double peak = equity[0], dd = 0.0;
    for (int i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double d = (peak - equity[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
    /* fitness penalty applied only in paper mode */
}

double calmar(double ret, const double *eq, int n) {
    double mdd = max_dd(eq, n);
    return mdd > 0.0 ? ret / mdd : 0.0;
}
