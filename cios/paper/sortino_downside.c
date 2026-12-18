/* paper-only; testnet safe; no keys, no live */
double cios_downside_dev(const double *r, int n, double tgt) {
    double s = 0.0;
    for (int i = 0; i < n; i++) {
        double d = r[i] - tgt;
        if (d < 0.0) s += d * d;
    }
    return s / (double)n;
}

double cios_paper_sortino(const double *r, int n, double tgt, double rf) {
    double dd = cios_downside_dev(r, n, tgt);
    if (dd == 0.0) return 0.0;
    double er = (r[n-1] - rf);
    return er / dd;
}
