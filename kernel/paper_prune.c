int paper_prune_pf(double pf, double thresh) {
	if (pf < thresh) return 0;
	return 1;
}
