#include <stdint.h>

int32_t calc_add_units(int32_t a, int32_t b) {
    return a + b;
}

int32_t calc_mul_units(int32_t a, int32_t b) {
    return a * b;
}

int main(void) {
    return calc_add_units(2, 3) + calc_mul_units(4, 5);
}
