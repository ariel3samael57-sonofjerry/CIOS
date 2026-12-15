int max_drawdown_duration(const double *equity, int n) {
  int max_dur = 0, cur_dur = 0;
  double peak = equity[0];
  for (int i = 1; i < n; ++i) {
    if (equity[i] > peak) peak = equity[i];
    else if (equity[i] < peak) ++cur_dur;
    if (cur_dur > max_dur) max_dur = cur_dur;
  }
  return max_dur;
}
