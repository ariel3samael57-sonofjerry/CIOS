double cios_fitness(double sharpe, double calmar, double w) {
    if (w < 0.0) w = 0.0;
double multi_tf_fitness(double *w, int n) {
  double s = 0.0;
  for (int i = 0; i < n; i++) s += w[i] * (1.0 / (i + 1));
  return s / n;
}
    if (w > 1.0) w = 1.0;
    return w * sharpe + (1.0 - w) * calmar;
}
