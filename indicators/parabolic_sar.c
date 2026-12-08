/* paper only; freestanding C11 */
double cios_parabolic_sar(const double *high, const double *low,
                          int len, double af0, double af_max, double *out) {
    if (len < 2) return 0.0;
    double sar = low[0];
    double ep = high[0];
    double af = af0;
    int up = 1;
    out[0] = sar;
    for (int i = 1; i < len; i++) {
        sar = sar + af * (ep - sar);
        if (up) {
            if (high[i] > ep) { ep = high[i]; af = (af < af_max) ? af + af0 : af; }
            if (low[i] < sar) { up = 0; sar = ep; ep = low[i]; af = af0; }
        } else {
            if (low[i] < ep) { ep = low[i]; af = (af < af_max) ? af + af0 : af; }
            if (high[i] > sar) { up = 1; sar = ep; ep = high[i]; af = af0; }
        }
        out[i] = sar;
    }
    return sar;
}
