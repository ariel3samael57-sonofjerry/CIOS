int adx_trend_strength_threshold(int adx, int threshold) {
    if (adx > threshold) return 1;
    return 0;
}
