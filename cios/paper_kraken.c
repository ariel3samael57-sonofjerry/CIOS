// paper kraken risk parity (freestanding C11)
static void risk_parity(double *w, const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) { w[i] = 1.0 / v[i]; s += w[i]; }
    for (int i = 0; i < n; i++) w[i] /= s;
}
