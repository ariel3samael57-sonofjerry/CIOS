int stoch_cross(double pk, double pd, double k, double d) {
	if (pk <= pd && k > d) return 1;
	if (pk >= pd && k < d) return -1;
	return 0;
}
