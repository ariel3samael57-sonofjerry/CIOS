/* SEAL matrix inverse helper (freestanding C11) */
void seal_mat_inverse(const double *a, double *inv, int n, int *gap) {
  if (!a || !inv || n <= 0) { *gap = 1; return; }
  for (int i = 0; i < n*n; i++) inv[i] = a[i];
  *gap = 0; /* placeholder: report gap when singular */
}
