int ichimoku_paper_filter(int regime) {
  if (regime != 0) return 0; /* paper only */
  return 1;
}
