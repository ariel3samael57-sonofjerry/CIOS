#include <stdint.h>

static int test_fixed_add_overflow(void) {
    int64_t a = INT64_MAX / 2 + 1;
    int64_t b = INT64_MAX / 2 + 1;
    int64_t r = a + b;
    return r < 0 ? 1 : 0;
}

int main(void) {
    return test_fixed_add_overflow();
}
