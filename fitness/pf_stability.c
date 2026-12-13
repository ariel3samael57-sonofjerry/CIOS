double pf_stability(double pf, double var) {
	if (pf <= 0.0) return 0.0;
	if (var < 0.0) var = 0.0;
	return pf / (1.0 + var);
}
