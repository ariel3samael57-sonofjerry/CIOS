int adx_slope_persist(int adx, int prev_adx, int thresh) {
    if (adx < thresh) return 0;
    int slope = adx - prev_adx;
    return slope > 0;
}
