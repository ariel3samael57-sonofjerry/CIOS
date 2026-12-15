int adx_walkforward_validate(int* thresholds, int n) {
  for (int i = 0; i < n-1; i++) if (thresholds[i] >= thresholds[i+1]) return 0;
  return 1;
}
