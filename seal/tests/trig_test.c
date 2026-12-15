#include <seal/fixed.h>
#include <assert.h>

int main(void) {
    fixed_t x = fixed_from_int(0);
    assert(fixed_sin(x) == 0);
    assert(fixed_cos(x) == fixed_from_int(1));
    x = fixed_from_int(1);
    assert(fixed_sin(x) != 0);
    return 0;
}
