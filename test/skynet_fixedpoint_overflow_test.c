#include <stdint.h>
#include <assert.h>

static int32_t skynet_fp_add(int32_t a, int32_t b) {
    int64_t r = (int64_t)a + b;
    if (r > INT32_MAX || r < INT32_MIN) return 0;
    return (int32_t)r;
}

int main(void) {
    assert(skynet_fp_add(INT32_MAX, 1) == 0);
    assert(skynet_fp_add(INT32_MIN, -1) == 0);
    return 0;
}
