double cios_sar_step(double high, double low, double *sar, double *af, double *ep, int is_long) {
    double next = *sar + *af * (*ep - *sar);
    if (is_long) {
        if (low < next) next = low;
        if (high > *ep) { *ep = high; if (*af < 0.2) *af += 0.02; }
    } else {
        if (high > next) next = high;
        if (low < *ep) { *ep = low; if (*af < 0.2) *af += 0.02; }
    }
    *sar = next;
    return next;
}
