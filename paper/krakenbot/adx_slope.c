int adx_slope_filter(double adx, double slope) {
    if (adx < 20.0) return 0;
    return slope > 0.1 && slope < 2.0;
}
