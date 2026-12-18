int regime_filter_ablate(float s, int mode) {
  if (mode == 0) return s > 0.5f;
  if (mode == 1) return s > 0.7f;
  return s > 0.3f;
}
