int dyn_lev_sim(int base, int risk) {
	if (risk < 0 || risk > 100) return 0;
	return (base * risk) / 100;
}
