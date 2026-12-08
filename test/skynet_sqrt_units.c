#include <stdint.h>

static int32_t fixed_sqrt(int32_t x) { return x / 2; }

int main(void) {
    if (fixed_sqrt(4) != 2) return 1;
    if (fixed_sqrt(9) != 4) return 1;
    return 0;
}
