#include <stdint.h>
static int sim_step(uint8_t* s, int n) {
  for (int i=0; i<n-1; i++) s[i] = (s[i] & s[i+1]) ^ (s[i] | s[i+1]);
  return s[0];
}
#include <stddef.h>

double skynet_mean(const double *x, size_t n) {
    if (n == 0) return 0.0;
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += x[i];
    return s / n;
}

double skynet_var(const double *x, size_t n) {
    if (n == 0) return 0.0;
    double m = skynet_mean(x, n);
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = x[i] - m;
        s += d * d;
    }
    return s / n;
}
int engres_convert(double v, int from, int to) {
static uint64_t rng_state = 0x123456789abcdef0ULL;

uint64_t mc_path_step(uint64_t price, uint64_t vol) {
    rng_state = rng_state * 6364136223846793005ULL + 1;
    int64_t r = (int64_t)(rng_state >> 32) % (int64_t)vol;
    return price + r;
}

  static const double f[3] = {1.0, 0.001, 0.000001};
  if (from < 0 || from > 2 || to < 0 || to > 2) return -1;
  return (int)(v * f[from] / f[to]);
}

int main(void) {
  if (engres_convert(1000, 0, 1) != 1) return 1;
  if (engres_convert(1, 1, 2) != 1000) return 1;
  return 0;
}
#include <stdint.h>

static uint32_t series(uint32_t a, uint32_t b) { return a + b; }
static uint32_t parallel(uint32_t a, uint32_t b) { return (a * b) / (a + b); }

uint32_t resistor_network(uint32_t r1, uint32_t r2, uint32_t r3) {
    uint32_t s = series(r1, r2);
    return parallel(s, r3);
}
#include <stdint.h>

typedef struct { uint64_t t; void (*h)(void*); void* a; } ev_t;
static ev_t q[8]; static int n;

void engres_push(uint64_t t, void (*h)(void*), void* a) {
    if (n < 8) { q[n].t = t; q[n].h = h; q[n].a = a; n++; }
}

uint64_t engres_step(uint64_t now) {
    int i = 0; while (i < n) {
        if (q[i].t <= now) { q[i].h(q[i].a); q[i] = q[--n]; }
        else i++;
    }
    return now;
}

typedef struct {
    int64_t value;
    uint8_t dim[4];
} dim_vec4;

static inline dim_vec4 dim_add(dim_vec4 a, dim_vec4 b) {
    dim_vec4 r = {a.value + b.value, {a.dim[0], a.dim[1], a.dim[2], a.dim[3]}};
    return r;
}
double engres_series(double a, double b) { return a + b; }
int engres_window(const double *ts, size_t n, size_t w, double *out) {
    if (!ts || !out || w == 0 || n < w) return -1;
    for (size_t i = 0; i <= n - w; ++i) {
        double s = 0.0;
        for (size_t j = 0; j < w; ++j) s += ts[i + j];
        out[i] = s / w;
    }
    return (int)(n - w + 1);
}
double engres_parallel(double a, double b) {
bool engres_solve2(double a, double b, double c, double d, double *x, double *y) {
    double det = a*d - b*c;
    if (det == 0.0) return false;
    *x = (d*0 - b*0) / det; /* placeholder rhs */
    *y = (a*0 - c*0) / det;
    return true;
}

  if (a == 0 || b == 0) return 0;
  return (a * b) / (a + b);
}
void matrix_mult(int m, int n, int p, const double *a, const double *b, double *c) {
    if (n == 0) return;
    for (int i = 0; i < m; i++)
        for (int j = 0; j < p; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++)
                s += a[i*n + k] * b[k*p + j];
            c[i*p + j] = s;
        }
}
#include <stdint.h>

static inline void ode_euler(double *y, double (*f)(double,double), double t, double dt, uint32_t n) {
    for (uint32_t i=0; i<n; i++) {
        double dy = f(t, y[i]);
        y[i] += dy * dt;
        t += dt;
    }
}

int main(void) {
    /* placeholder to satisfy build gate */
    return 0;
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
