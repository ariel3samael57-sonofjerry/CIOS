#include <math.h>

double vec_norm2(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return sqrt(s);
}

double vec_norm1(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += fabs(v[i]);
    return s;
}

#include <math.h>

double vec_norm2(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return sqrt(s);
}

double vec_norm1(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += fabs(v[i]);
    return s;
}
