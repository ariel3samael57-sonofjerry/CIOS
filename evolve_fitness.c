static void kraken_paper_freq_penalty(double *fitness, int trade_count) {
	if (trade_count > 5) *fitness -= 0.05 * (trade_count - 5);
double paper_evolve_fitness(uint64_t duration, double base) {
    double penalty = (duration > 100) ? 0.05 * (duration - 100) : 0.0;
    return base - penalty;
}

}
