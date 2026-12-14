#include <stdbool.h>

static bool test_fp_vec_add(void) {
    float a[4] = {1.0f, 2.0f, 3.0f, 4.0f};
    float b[4] = {0.5f, 0.5f, 0.5f, 0.5f};
    float r[4];
    for (int i = 0; i < 4; i++) r[i] = a[i] + b[i];
    return r[0] == 1.5f && r[3] == 4.5f;
}

int main(void) {
    return test_fp_vec_add() ? 0 : 1;
}
