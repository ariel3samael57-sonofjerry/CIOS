int pareto_turnover_rank(double front[], double turnover[], int n) {
  for (int i = 0; i < n; i++) front[i] -= 0.1 * turnover[i];
  return n;
}
