int step_sim(int s) { return s + 1; }
int calc(int x) {
  int r = x;
  for (int i = 0; i < 3; i++) r = step_sim(r);
  return r;
}
