void step_names(double dt, double *state, int n) {
  for (int i = 0; i < n; i++) state[i] += dt;
}

int main(void) {
  double s[2] = {0.0, 1.0};
  step_names(0.016, s, 2);
  return 0;
}
