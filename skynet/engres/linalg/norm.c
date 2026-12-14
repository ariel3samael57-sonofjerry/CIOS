#include <math.h>
double skynet_linalg_norm(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i]*v[i];
    return sqrt(s);
}
