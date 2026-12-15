#include <stdint.h>

static int32_t convert_units(int32_t value, int32_t factor) {
    return value * factor;
}

int stem_calculator(void) {
    int32_t mass_kg = 5;
    int32_t mass_g = convert_units(mass_kg, 1000);
    (void)mass_g;
    return 0;
}
