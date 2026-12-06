#include "skynet/units.h"

int main(void) {
    vec2 pos = units_check(vec2_new(1.0, 2.0), UNIT_METER);
    vec2 vel = units_check(vec2_new(0.5, 0.0), UNIT_METER_PER_SEC);
    vec2 next = vec2_add(pos, vel);
    units_assert(next, UNIT_METER);
    return 0;
}
