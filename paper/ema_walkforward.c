int ema_walk_forward_paper(int *prices, int n, int p) {
  if (n < p) return 0;
  int ema = prices[0];
  for (int i = 1; i < n; i++) ema = (prices[i] * 2 + ema * (p-1)) / p;
  return ema;
}
