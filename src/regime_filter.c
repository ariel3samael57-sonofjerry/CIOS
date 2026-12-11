int adx_slope_change(const double *adx, int len) {
/* regime filter: realized vol bands (paper only) */
static int regime_filter(double rv, double band) {
    if (rv > band) return 1; /* high regime */
    if (rv < band * 0.5) return -1; /* low */
    return 0;
}
    if (len < 3) return 0;
bool regime_switch_filter(double vol, double band_low, double band_high) {
    if (vol > band_high) return true;
    if (vol < band_low) return true;
    return false;
}
    double s0 = adx[len-1] - adx[len-2];
    double s1 = adx[len-2] - adx[len-3];
    return (s0 > 0 && s1 <= 0) || (s0 < 0 && s1 >= 0);
}
