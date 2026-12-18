#include <seal/math.h>
#include <assert.h>

int main(void) {
    assert(seal_feq(seal_nan(), seal_nan()) == 0);
    assert(seal_feq(seal_inf(), seal_inf()) == 1);
    assert(seal_feq(-seal_inf(), seal_inf()) == 0);
    assert(seal_feq(seal_nextafter(1.0, 2.0), 1.0) == 0);
    return 0;
}
