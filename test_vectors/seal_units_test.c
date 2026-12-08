// Test vectors for SEAL units conversion
// Each test verifies conversion between units using SEAL library functions.
// Format: convert(value, from_unit, to_unit) == expected

#include <assert.h>
#include "seal_units.h"

int main(void) {
    // Length conversions
    assert(seal_convert_length(1.0, SEAL_UNIT_METER, SEAL_UNIT_KILOMETER) == 0.001);
    assert(seal_convert_length(1000.0, SEAL_UNIT_METER, SEAL_UNIT_KILOMETER) == 1.0);

    // Mass conversions
    assert(seal_convert_mass(1.0, SEAL_UNIT_KILOGRAM, SEAL_UNIT_GRAM) == 1000.0);
    assert(seal_convert_mass(500.0, SEAL_UNIT_GRAM, SEAL_UNIT_KILOGRAM) == 0.5);

    // Time conversions
    assert(seal_convert_time(60.0, SEAL_UNIT_SECOND, SEAL_UNIT_MINUTE) == 1.0);
    assert(seal_convert_time(2.0, SEAL_UNIT_HOUR, SEAL_UNIT_MINUTE) == 120.0);

    return 0;
}
