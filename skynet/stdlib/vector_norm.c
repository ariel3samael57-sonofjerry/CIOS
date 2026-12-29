#include <math.h>
double units_vector_norm(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return sqrt(s);
}
double skynet_vec_norm2(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return sqrt(s);
}

#include <math.h>

/* test vectors: [3,4] -> 25.0; [1,1,1] -> 3.0 */
