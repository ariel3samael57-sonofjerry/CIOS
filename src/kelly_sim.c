double kelly_fraction(double p, double b) {
	if (b <= 0.0) return 0.0;
	if (p < 0.0) p = 0.0;
	if (p > 1.0) p = 1.0;
	return p - (1.0 - p) / b;
}
