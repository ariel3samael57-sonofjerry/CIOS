#include <stdint.h>

void vec3_cross(int32_t r[3], const int32_t a[3], const int32_t b[3]) {
    r[0] = a[1]*b[2] - a[2]*b[1];
    r[1] = a[2]*b[0] - a[0]*b[2];
    r[2] = a[0]*b[1] - a[1]*b[0];
}
