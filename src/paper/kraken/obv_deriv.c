double obv_deriv(double p, double pp, double v, double obv) {
  if (p > pp) return obv + v;
  if (p < pp) return obv - v;
  return obv;
}
