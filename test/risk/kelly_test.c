#include <assert.h>
#include "risk/kelly.h"

int main(void) {
    /* Kelly f* = (p(b+1)-1)/b ; paper only */
    double f = kelly_fraction(0.6, 1.0); /* p=0.6, b=1.0 */
    assert(f > 0.19 && f < 0.21);
    f = kelly_fraction(0.4, 2.0);
    assert(f > 0.09 && f < 0.11);
    return 0;
}
