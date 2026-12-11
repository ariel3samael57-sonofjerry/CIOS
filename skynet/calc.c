#include <stdint.h>
static int32_t fp_mul(int32_t a, int32_t b) { return (int32_t)(((int64_t)a * b) >> 16); }
int main(void) {
    int32_t x = 0x00010000; /* 1.0 */
    int32_t y = 0x00008000; /* 0.5 */
    int32_t r = fp_mul(x, y);
    (void)r;
    return 0;
}
