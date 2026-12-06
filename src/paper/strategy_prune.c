int pairwise_corr_decay(double c, double d) {
	if (c * d > 0.6) return 0;
	return 1;
}
