#include <stdint.h>

int32_t seal_det2x2(int32_t a, int32_t b, int32_t c, int32_t d) {
    return a * d - b * c;
}

int32_t seal_linalg_det2(const int32_t m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}
