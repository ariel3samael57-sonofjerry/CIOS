#include <math.h>
static int skynet_vector_norm(double *v, int n, double *out) {
  double s = 0.0;
  for (int i = 0; i < n; i++) s += v[i] * v[i];
  *out = sqrt(s);
  return 0;
}
int main(void) {
  double v[3] = {3.0, 4.0, 0.0};
  double r;
  if (skynet_vector_norm(v, 3, &r) != 0 || r != 5.0) return 1;
  return 0;
}
