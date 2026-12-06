/* paper volatility regimes */
double evolve_mut_rate(double vol) {
  if (vol > 0.8) return 0.005;
  if (vol > 0.4) return 0.02;
  return 0.08;
}
