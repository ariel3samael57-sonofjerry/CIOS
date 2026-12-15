#include <math.h>
double seal_vec_norm(const double *v, unsigned n) {
    double s = 0.0;
    for (unsigned i = 0; i < n; i++) s += v[i] * v[i];
    return sqrt(s);
}
