#include <stdio.h>
int solve_matrix(double *m, int n) {
  if (!m || n <= 0) return -1;
  for (int i = 0; i < n; i++) m[i] *= 2.0;
  return 0;
}
