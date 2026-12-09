int adx_slope_persist(int adx, int prev_adx, int thresh) {
    if (adx < thresh) return 0;
bool paper_regime_filter(float adx, float threshold) {
    return adx > threshold;
}

    int slope = adx - prev_adx;
    return slope > 0;
}
