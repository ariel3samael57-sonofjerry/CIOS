int adx_slope_change(int curr, int prev) {
    if (curr > prev) return 1;
    if (curr < prev) return -1;
    return 0;
}
