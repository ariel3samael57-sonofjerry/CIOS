int adx_slope_change(const double *adx, int len) {
    if (len < 3) return 0;
    double s0 = adx[len-1] - adx[len-2];
    double s1 = adx[len-2] - adx[len-3];
    return (s0 > 0 && s1 <= 0) || (s0 < 0 && s1 >= 0);
}
