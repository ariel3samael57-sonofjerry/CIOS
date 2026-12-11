#include <stdint.h>

typedef struct { float x, y, z; uint32_t tag; } vec3;

vec3 vadd(vec3 a, vec3 b) { a.x+=b.x; a.y+=b.y; a.z+=b.z; return a; }
vec3 vscale(vec3 a, float s) { a.x*=s; a.y*=s; a.z*=s; return a; }
float vdot(vec3 a, vec3 b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
#include <stddef.h>

double skynet_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

double skynet_norm(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}
