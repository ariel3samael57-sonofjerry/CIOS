#include <stdint.h>
int64_t fp_mat2_det(int64_t a, int64_t b, int64_t c, int64_t d) {
    return a * d - b * c;
}
