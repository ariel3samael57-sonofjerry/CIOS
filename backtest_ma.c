static int dual_ma_crossover(const int *prices, int n, int fast, int slow) {
  if (n < slow) return 0;
  int sumf = 0, sums = 0;
  for (int i = 0; i < fast; i++) sumf += prices[n - 1 - i];
  for (int i = 0; i < slow; i++) sums += prices[n - 1 - i];
  int maf = sumf / fast;
  int mas = sums / slow;
  return (maf > mas) ? 1 : (maf < mas) ? -1 : 0;
}
