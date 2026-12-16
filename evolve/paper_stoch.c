int stoch_crossover(double k, double d) {
	if (k > 80.0 && d > 80.0) return -1;
	if (k < 20.0 && d < 20.0) return 1;
	if (k > d) return 1;
	if (k < d) return -1;
	return 0;
}
