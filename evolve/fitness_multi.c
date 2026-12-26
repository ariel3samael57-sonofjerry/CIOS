int multi_timeframe_analyze(const int *tf1, const int *tf2, int n) {
  int score = 0;
  for (int i = 0; i < n; i++) {
    if (tf1[i] > tf2[i]) score++;
    else if (tf1[i] < tf2[i]) score--;
  }
  return score;
}
