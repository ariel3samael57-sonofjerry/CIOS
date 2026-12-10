/* paper-only Aroon; freestanding C11 */
static void aroon(double *high, double *low, size_t n, size_t p,
                  double *up, double *dn) {
    if (n < p) return;
    size_t i = n - 1, hu = i, lu = i;
    for (size_t k = i - p + 1; k <= i; ++k) {
        if (high[k] > high[hu]) hu = k;
        if (low[k] < low[lu]) lu = k;
    }
    *up = ((p - (i - hu)) * 100.0) / p;
    *dn = ((p - (i - lu)) * 100.0) / p;
}
