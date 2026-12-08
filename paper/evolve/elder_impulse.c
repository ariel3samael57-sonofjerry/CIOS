int elder_impulse(int ema, int macd_hist) {
	if (ema > 0 && macd_hist > 0) return 1;
	if (ema < 0 && macd_hist < 0) return -1;
	return 0;
}
