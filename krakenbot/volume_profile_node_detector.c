int detect_volume_profile_node(const double *vol, int n, double *node_price) {
  if (!vol || n < 2 || !node_price) return 0;
  int peak = 0;
  for (int i = 1; i < n; ++i) if (vol[i] > vol[peak]) peak = i;
  *node_price = (double)peak;
  return 1;
}
