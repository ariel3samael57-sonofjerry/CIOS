int walk_forward_expanding(const int *returns, int n, int min_train, int step) {
  if (n <= min_train) return 0;
  int score = 0;
  for (int train = min_train; train < n; train += step) {
    int test_end = train + step;
    if (test_end > n) test_end = n;
    for (int i = train; i < test_end; ++i) score += returns[i];
  }
  return score;
}
