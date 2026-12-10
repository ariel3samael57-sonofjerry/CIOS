#include <seal/units.h>

int test_units_vector_add(void) {
    vec3 a = units_vec3(1.0, UNIT_METER);
    vec3 b = units_vec3(2.0, UNIT_METER);
    vec3 r = units_vec3_add(a, b);
    return units_equal(r, units_vec3(3.0, UNIT_METER)) ? 0 : 1;
}
