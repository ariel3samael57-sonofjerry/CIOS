#include <assert.h>
#include <math.h>

typedef struct { double x, y, z; } vec3;

static vec3 cross(vec3 a, vec3 b) {
    return (vec3){a.y*b.z - a.z*b.y, a.z*b.x - a.x*b.z, a.x*b.y - a.y*b.x};
}

static vec3 normalize(vec3 v) {
    double len = sqrt(v.x*v.x + v.y*v.y + v.z*v.z);
    return len > 0 ? (vec3){v.x/len, v.y/len, v.z/len} : v;
}

int main(void) {
    vec3 a = {1,0,0}, b = {0,1,0};
    vec3 c = cross(a, b);
    assert(c.x == 0 && c.y == 0 && c.z == 1);
    vec3 n = normalize((vec3){3,4,0});
    assert(fabs(n.x*n.x + n.y*n.y - 1) < 1e-9);
    return 0;
}
#include "linalg.h"

int test_dot(void) {
    float a[3] = {1,2,3};
    float b[3] = {4,5,6};
    return dot(a,b,3) == 32.0f;
}

int test_norm(void) {
    float v[3] = {3,4,0};
    return norm(v,3) == 5.0f;
}

int main(void) {
    return !(test_dot() && test_norm());
}
