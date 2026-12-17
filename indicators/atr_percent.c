double atrp(double h, double l, double c, double pc) {
	double tr = h - l;
	if (h - pc > tr) tr = h - pc;
	if (pc - l > tr) tr = pc - l;
	return (tr / c) * 100.0;
}
