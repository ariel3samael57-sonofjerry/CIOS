#include <stdint.h>

int32_t seal_linalg_det2(const int32_t m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}
