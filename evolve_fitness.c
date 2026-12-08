static void kraken_paper_freq_penalty(double *fitness, int trade_count) {
	if (trade_count > 5) *fitness -= 0.05 * (trade_count - 5);
}
