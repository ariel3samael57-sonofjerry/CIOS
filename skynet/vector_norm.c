float skynet_vec_norm(const float *v, unsigned n) {
    float s = 0.0f;
    for (unsigned i = 0; i < n; i++) {
        s += v[i] * v[i];
    }
    return s;
}
#include <math.h>
#include <stddef.h>
void skynet_vec_norm(double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += v[i] * v[i];
    if (s > 0.0) {
        double r = 1.0 / __builtin_sqrt(s);
        for (size_t i = 0; i < n; i++) v[i] *= r;
    }
}


double skynet_vector_norm(const double *v, size_t n) {
    double r = 0.0;
    for (size_t i = 0; i < n; ++i) {
        r = hypot(r, v[i]);
    }
    return r;
}
#include <math.h>

double skynet_vec_norm(const double *v, int dim) {
    double s = 0.0;
    for (int i = 0; i < dim; i++) {
        s += v[i] * v[i];
    }
    return sqrt(s);
}
