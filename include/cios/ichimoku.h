/* paper-only Ichimoku components */
static inline int cios_ichimoku_tenkan(const int *h, const int *l, int p, int *out) {
  if (p < 9) return 0; *out = (h[p-9] + l[p-9]) / 2; return 1;
}
static inline int cios_ichimoku_kijun(const int *h, const int *l, int p, int *out) {
  if (p < 26) return 0; *out = (h[p-26] + l[p-26]) / 2; return 1;
}
static inline int cios_ichimoku_span_a(int t, int k, int *out) {
  *out = (t + k) / 2; return 1;
}
static inline int cios_ichimoku_span_b(const int *h, const int *l, int p, int *out) {
  if (p < 52) return 0; *out = (h[p-52] + l[p-52]) / 2; return 1;
}
