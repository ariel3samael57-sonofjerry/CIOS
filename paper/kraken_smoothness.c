double equity_smoothness(const double *curve, int len) {
	if (len < 2) return 0.0;
	double sum = 0.0;
	for (int i = 0; i < len; i++) sum += curve[i];
	double mean = sum / len;
	double sumsq = 0.0;
	for (int i = 0; i < len; i++) {
		double d = curve[i] - mean;
		sumsq += d * d;
	}
	return sumsq / len;
}
