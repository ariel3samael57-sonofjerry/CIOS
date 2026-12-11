#include <stdint.h>

static const int32_t la_vec_a[4] = {1, 2, 3, 4};
static const int32_t la_vec_b[4] = {5, 6, 7, 8};
static const int32_t la_mat[2][2] = {{1, 0}, {0, 1}};

int la_test_dot(void) {
    int32_t s = 0;
    for (int i = 0; i < 4; i++) s += la_vec_a[i] * la_vec_b[i];
    return s == 70;
}
