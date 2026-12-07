double pop_entropy(const double *p, int n) {
	double e = 0.0;
	for (int i = 0; i < n; i++)
		if (p[i] > 0.0)
			e -= p[i] * log(p[i]);
	return e;
}
