int volume_profile_backtest_eth_usdt(const double *prices, const double *volumes, int n, double *profile) {
  for (int i = 0; i < n; i++) profile[i % 100] += volumes[i];
  return 0;
}
