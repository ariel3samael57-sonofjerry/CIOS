#include <math.h>

double skynet_vec_norm(const double *v, int dim) {
    double s = 0.0;
    for (int i = 0; i < dim; i++) {
        s += v[i] * v[i];
    }
    return sqrt(s);
}
