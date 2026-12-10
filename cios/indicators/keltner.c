double keltner_breakout(double price, double ema, double atr, double mult) {
	double upper = ema + atr * mult;
	double lower = ema - atr * mult;
	if (price > upper) return 1.0;
	if (price < lower) return -1.0;
	return 0.0;
}
