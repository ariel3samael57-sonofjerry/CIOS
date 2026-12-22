int regime_switch_count(int regime, int prior) {
	static int cnt;
	if (regime != prior) ++cnt;
	return cnt;
}
