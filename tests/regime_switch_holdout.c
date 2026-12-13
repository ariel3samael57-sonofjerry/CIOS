int regime_switch_holdout(int* returns, int n, int window) {
  int hold = 0;
  for (int i = window; i < n; i++) {
    if (returns[i] > returns[i-1]) hold = 1;
  }
  return hold;
}
