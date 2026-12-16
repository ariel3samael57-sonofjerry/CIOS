#include <stdint.h>
#include <stdlib.h>

static uint64_t anchor_date_randomize(uint64_t base, uint32_t window) {
    if (window == 0) return base;
    uint32_t r = (uint32_t)(rand() % (int)window);
    return base - r;
}

int main(void) {
    srand(42);
    uint64_t a = anchor_date_randomize(20241201, 30);
    if (a > 20241201 || a < 20241101) return 1;
    return 0;
}
