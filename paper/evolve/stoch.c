int stoch_xover(int k, int d) {
	if (k > 80 && d < k) return -1;
	if (k < 20 && d > k) return 1;
	return 0;
}
