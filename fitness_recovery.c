double fitness_recovery_time(double drawdown, double rate) {
	if (rate <= 0.0) return -1.0;
	return drawdown / rate;
}
