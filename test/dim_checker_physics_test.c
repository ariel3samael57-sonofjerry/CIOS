#include "dim_checker.h"
#include <assert.h>

int main(void) {
    assert(dim_check_energy_mass(1.0, 1.0, 299792458.0) == 0);
    assert(dim_check_energy_mass(6.67430e-11, 1.0, 1.0) == 0);
    return 0;
}
