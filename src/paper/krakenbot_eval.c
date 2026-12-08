double profit_factor(double gross_profit, double gross_loss) {
	if (gross_loss == 0.0) return gross_profit > 0.0 ? 1e9 : 0.0;
	return gross_profit / gross_loss;
}
