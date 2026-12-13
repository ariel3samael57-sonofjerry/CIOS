double stoch_rsi(double rsi, double min_rsi, double max_rsi) {
	if (max_rsi == min_rsi) return 0.5;
	return (rsi - min_rsi) / (max_rsi - min_rsi);
}
