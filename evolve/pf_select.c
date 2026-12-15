float pf_weighted_select(float *pf, int n) {
  float s = 0.0f; int i;
  for (i = 0; i < n; i++) s += pf[i] > 0.0f ? pf[i] : 0.0f;
  if (s == 0.0f) return 0.0f;
  float r = 0.0f; /* caller supplies rand in [0,s) */
  for (i = 0; i < n; i++) { r -= pf[i]; if (r <= 0.0f) return (float)i; }
  return (float)(n-1);
}
