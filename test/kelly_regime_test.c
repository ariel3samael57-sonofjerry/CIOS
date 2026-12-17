#include <assert.h>
#include "risk/kelly.h"

int main(void) {
    /* paper-only regime split tests */
    double bull = kelly_fraction(0.6, 1.5, REGIME_BULL);
    double bear = kelly_fraction(0.4, 0.8, REGIME_BEAR);
    assert(bull > 0.0 && bull < 1.0);
    assert(bear >= 0.0 && bear < bull);
    assert(is_paper_only());
    return 0;
}
