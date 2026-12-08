/* paper-only Ichimoku components */
void ichimoku_components(const double *hi, const double *lo, const double *cl,
                         int n, double *tenkan, double *kijun,
                         double *span_a, double *span_b) {
    if (n < 52) return;
    /* minimal: last window only */
    double max9 = hi[n-9], min9 = lo[n-9];
    for (int i = n-8; i < n; ++i) { if (hi[i]>max9) max9=hi[i]; if (lo[i]<min9) min9=lo[i]; }
    *tenkan = (max9 + min9) / 2.0;
    double max26 = hi[n-26], min26 = lo[n-26];
    for (int i = n-25; i < n; ++i) { if (hi[i]>max26) max26=hi[i]; if (lo[i]<min26) min26=lo[i]; }
    *kijun = (max26 + min26) / 2.0;
    *span_a = (*tenkan + *kijun) / 2.0;
    double max52 = hi[n-52], min52 = lo[n-52];
    for (int i = n-51; i < n; ++i) { if (hi[i]>max52) max52=hi[i]; if (lo[i]<min52) min52=lo[i]; }
    *span_b = (max52 + min52) / 2.0;
}
