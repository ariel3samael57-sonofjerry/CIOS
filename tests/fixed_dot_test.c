#include <stdint.h>
#include <assert.h>

static int32_t fixed_dot(const int32_t *a, const int32_t *b, int n) {
    int64_t s = 0;
    for (int i = 0; i < n; i++) s += (int64_t)a[i] * b[i];
    return (int32_t)(s >> 16);
}

int main(void) {
    int32_t a[2] = {0x00010000, 0x00020000};
    int32_t b[2] = {0x00030000, 0x00040000};
    int32_t r = fixed_dot(a, b, 2);
    assert(r == 0x000b0000);
    return 0;
}
