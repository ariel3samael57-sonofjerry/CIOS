int macd_crossover(double prev_m, double prev_s, double m, double s) {
	if (prev_m <= prev_s && m > s) return 1;
	if (prev_m >= prev_s && m < s) return -1;
	return 0;
}
