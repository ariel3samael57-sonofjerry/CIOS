#include <stdint.h>
#include <stdbool.h>

static bool check_add_u64(uint64_t a, uint64_t b, uint64_t *res) {
    if (a > UINT64_MAX - b) return false;
    *res = a + b;
    return true;
}

int main(void) {
    uint64_t r;
    if (check_add_u64(UINT64_MAX, 1, &r)) return 1;
    if (!check_add_u64(1, 2, &r) || r != 3) return 1;
    return 0;
}
