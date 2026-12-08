static int rsi_div_filter(double rsi, double price_change) {
	if (rsi > 70.0 && price_change < 0.0) return 0;
	if (rsi < 30.0 && price_change > 0.0) return 0;
	return 1;
}
