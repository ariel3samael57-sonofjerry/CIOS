#include <stdint.h>

typedef int32_t fixed_t;
#define FIXED_SHIFT 16

fixed_t fixed_mat4_det(const fixed_t m[16]) {
    fixed_t a = m[0], b = m[1], c = m[2], d = m[3];
    fixed_t e = m[4], f = m[5], g = m[6], h = m[7];
    fixed_t i = m[8], j = m[9], k = m[10], l = m[11];
    fixed_t n = m[12], o = m[13], p = m[14], q = m[15];
    fixed_t det = a*(f*(k*q - l*p) - g*(j*q - l*o) + h*(j*p - k*o))
                - b*(e*(k*q - l*p) - g*(i*q - l*n) + h*(i*p - k*n))
                + c*(e*(j*q - l*o) - f*(i*q - l*n) + h*(i*o - j*n))
                - d*(e*(j*p - k*o) - f*(i*p - k*n) + g*(i*o - j*n));
    return det >> FIXED_SHIFT;
}
