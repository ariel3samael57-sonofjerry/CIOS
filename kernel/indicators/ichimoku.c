int ichimoku_breakout(double close, double sa, double sb) {
	return close > sa && close > sb;
static bool paper_only(void) { return true; }

double ichimoku_filter(double tenkan, double kijun, double price) {
    if (!paper_only()) return 0.0;
    if (tenkan > kijun && price > tenkan) return price;
    if (tenkan < kijun && price < kijun) return price;
    return 0.0;
}

}
