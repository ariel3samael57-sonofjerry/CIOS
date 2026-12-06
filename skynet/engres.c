#include <stdint.h>

static inline void ode_euler(double *y, double (*f)(double,double), double t, double dt, uint32_t n) {
    for (uint32_t i=0; i<n; i++) {
        double dy = f(t, y[i]);
        y[i] += dy * dt;
        t += dt;
    }
}

double linalg_norm(const double *v, uint32_t n) {
    double s=0.0;
    for (uint32_t i=0; i<n; i) s += v[i]*v[i];
    return s;
}

typedef int64_t engres_t;

static inline engres_t engres_from_int(int v) {
    return (engres_t)v << 32;
}

static inline engres_t engres_add(engres_t a, engres_t b) {
    return a + b;
}

static inline int engres_to_int(engres_t v) {
    return (int)(v >> 32);
}
