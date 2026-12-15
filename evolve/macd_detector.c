int macd_hist_cross(double prev, double curr) {
    if (prev <= 0.0 && curr > 0.0) return 1;
    if (prev >= 0.0 && curr < 0.0) return -1;
    return 0;
}
