#include <stdint.h>
int vm_test_erc20_template(void) {
    uint64_t bal = 1000;
    bal -= 100;
    return bal == 900 ? 0 : 1;
}
