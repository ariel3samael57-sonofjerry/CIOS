#include <math.h>

double skynet_vector_norm(const double *v, int len) {
    double s = 0.0;
    for (int i = 0; i < len; i++) {
        s += v[i] * v[i];
    }
    return sqrt(s);
}
