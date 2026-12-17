int macd_hist_cross(int prev, int curr) {
	if ((prev < 0 && curr >= 0) || (prev > 0 && curr <= 0))
		return 1;
	return 0;
}
