#include <math.h>
double skynet_vec_norm2(const double *v, int n) {
double skynet_vec_norm2(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double x = v[i];
        s += x * x;
    }
    return s;
}

double skynet_vec_norm1(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; ++i) s += (v[i] < 0 ? -v[i] : v[i]);
    return s;
}

  double s = 0.0;
  for (int i = 0; i < n; i++) s += v[i]*v[i];
  return sqrt(s);
}
