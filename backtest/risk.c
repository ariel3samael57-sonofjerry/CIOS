/* paper-only session risk cap */
int backtest_risk_cap(int exposure, int cap) {
	if (exposure > cap) return cap;
	return exposure;
}
