int dot(const int *x, const int *y, unsigned n) {
  int r = 0;
  for (unsigned i = 0; i < n; ++i)
    r += x[i] * y[i];
  return r;
}
