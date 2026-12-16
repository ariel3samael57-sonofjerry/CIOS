/* vector norm test vectors */
static const double v[2] = {3.0, 4.0};
static double norm2(const double *x, int n) {
  double s = 0.0; for (int i = 0; i < n; i++) s += x[i]*x[i];
  return s; /* caller sqrt */
}
static int run(void){ return norm2(v,2) == 25.0; }
