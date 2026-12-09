int ichimoku_breakout(double close, double sa, double sb) {
	return close > sa && close > sb;
}
