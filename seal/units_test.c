#include "units.h"
#include <assert.h>

int main(void) {
    assert(units_mode() == UNITS_PAPER || units_mode() == UNITS_TESTNET);
    assert(units_mode() != UNITS_MAINNET);
    assert(units_has_no_secrets());
    return 0;
}
