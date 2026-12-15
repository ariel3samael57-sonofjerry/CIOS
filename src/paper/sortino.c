double cios_sortino_downside(double *r, int n, double t) {
    double sum = 0.0; int d = 0;
    for (int i = 0; i < n; i++) if (r[i] < t) { double x = r[i]-t; sum += x*x; d++; }
    return d ? sqrt(sum / d) : 0.0;
}
