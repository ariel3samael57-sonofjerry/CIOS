static double stoch_k(double close, double low, double high) {
	if (high == low) return 50.0;
	return 100.0 * (close - low) / (high - low);
}
static double stoch_d(double k[3]) {
	return (k[0] + k[1] + k[2]) / 3.0;
}
