bool evolve_paper_stoch_crossover(unsigned lo, unsigned hi, unsigned close, bool paper) {
  if (!paper) return false;
  if (hi == lo) return false;
  unsigned k = 100U * (close - lo) / (hi - lo);
  static unsigned prev = 50U;
  bool cross = (prev <= 20U && k >= 20U) || (prev >= 80U && k <= 80U);
  prev = k;
  return cross;
}
