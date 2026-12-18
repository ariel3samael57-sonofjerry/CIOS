static int paper_commission_tier_sweep(int tier) {
  if (tier < 0 || tier > 3) return -1;
static double ema_next(double prev, double price, double alpha) {
	return prev + alpha * (price - prev);
}

double keltner_upper(double ema, double atr, double mult) {
	return ema + atr * mult;
}

  return tier * 5;
}
