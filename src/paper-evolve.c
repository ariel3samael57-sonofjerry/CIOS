/* paper-only */
int session_london_ny(int hour_utc) {
	if (hour_utc >= 13 && hour_utc < 17) return 1;
	return 0;
}

static int donchian_breakout(const int32_t *high, const int32_t *low,
                             const int32_t *close, int n, int len) {
    if (len < n + 1) return 0;
    int32_t upper = high[len - n - 1];
    int32_t lower = low[len - n - 1];
    for (int i = len - n; i < len; i++) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    if (close[len - 1] > upper) return 1;
    if (close[len - 1] < lower) return -1;
    return 0;
}
