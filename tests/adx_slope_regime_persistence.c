int adx_slope_regime_persistence(int *adx, int len, int thresh) {
    if (len < 3) return 0;
    int up = 0, down = 0;
    for (int i = 1; i < len; i++) {
        int d = adx[i] - adx[i-1];
        if (d > 0) up++; else if (d < 0) down++;
    }
    return (up > down) && (adx[len-1] > thresh);
}
