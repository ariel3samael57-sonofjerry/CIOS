static int max_dd_dur(const double *equity, int n) {
  int dur = 0, max_dur = 0; double peak = equity[0];
  for (int i = 1; i < n; ++i) {
    if (equity[i] > peak) peak = equity[i];
    else if (peak - equity[i] > 0) { ++dur; if (dur > max_dur) max_dur = dur; }
    else dur = 0;
  } return max_dur;
}
