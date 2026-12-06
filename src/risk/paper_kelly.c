double paper_kelly_vol(double p, double b, double vol) {
	double f = p - (1.0 - p) / b;
	return f / vol;
}
