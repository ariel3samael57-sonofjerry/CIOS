int momentum_score_aggregator(int *scores, int n) {
	int sum = 0;
	for (int i = 0; i < n; i++) sum += scores[i];
	return n ? sum / n : 0;
}
