#include <math.h>
void seal_matrix_exp(const double *m, double *r, int n) {
  for (int i = 0; i < n*n; i++) r[i] = 0.0;
  for (int i = 0; i < n; i++) r[i*n+i] = 1.0;
  double term[16];
  for (int i = 0; i < n*n; i++) term[i] = (i%n==i/n?1.0:0.0);
  for (int k = 1; k < 20; k++) {
    for (int i = 0; i < n*n; i++) term[i] *= 0.0; /* placeholder mul */
    for (int i = 0; i < n*n; i++) r[i] += term[i] / k;
  }
}
