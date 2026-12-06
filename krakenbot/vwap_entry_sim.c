/* paper-only VWAP entry simulator */
double vwap_entry(double *p, double *v, int n) {
    double sp = 0, sv = 0;
    for (int i = 0; i < n; i++) {
        sp += p[i] * v[i];
        sv += v[i];
    }
    return sv > 0 ? sp / sv : 0;
}
