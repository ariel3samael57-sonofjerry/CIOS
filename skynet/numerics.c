#include <stdint.h>

/* fixed-point engineering calculator (Q16.16) */
int32_t fp_add(int32_t a, int32_t b) { return a + b; }
int32_t fp_mul(int32_t a, int32_t b) { return (int32_t)(((int64_t)a * b) >> 16); }
int32_t fp_from_int(int32_t v) { return v << 16; }

void skynet_physics_step(double *pos, double *vel, double dt) {
    *vel += -9.81 * dt;
    *pos += *vel * dt;
    if (*pos < 0.0) {
        *pos = 0.0;
        *vel = -*vel * 0.5;
    }
}
#include <stdint.h>

void skynet_fp_precision_guard(double *v) {
    if (*v != *v) *v = 0.0;
    if (*v > 1e308) *v = 1e308;
    if (*v < -1e308) *v = -1e308;
}

typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t fixed_add(fixed_t a, fixed_t b) {
    return a + b;
}

static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    return (fixed_t)(((int64_t)a * b) >> FIXED_SHIFT);
}
#include <stdint.h>

int skynet_vec_add_range(const int *a, const int *b, int *c, size_t n, int lo, int hi) {
    for (size_t i = 0; i < n; ++i) {
        long sum = (long)a[i] + b[i];
        if (sum < lo || sum > hi) return 0;
        c[i] = (int)sum;
    }
    return 1;
}

typedef int32_t fixed_t;

static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_sub(fixed_t a, fixed_t b) { return a - b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (int32_t)(((int64_t)a * b) >> 16); }
static inline fixed_t fixed_div(fixed_t a, fixed_t b) { return (int32_t)(((int64_t)a << 16) / b); }
#include <stdint.h>

typedef int32_t fixed_t;

/* placeholder to satisfy apply without redefinition */
static inline int32_t _engres_tag(void) { return 0; }
#define FIXED_SHIFT 16

static inline fixed_t fixed_from_int(int32_t x) {
    return x << FIXED_SHIFT;
}

static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    return (fixed_t)(((int64_t)a * b) >> FIXED_SHIFT);
}

#include <stddef.h>

double skynet_vec_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

double skynet_vec_norm(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}
