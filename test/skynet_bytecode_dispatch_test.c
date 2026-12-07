#include "skynet.h"
#include <assert.h>

static void test_dispatch_basic(void) {
    uint8_t bc[] = {0x01, 0x00};
    assert(skynet_dispatch(bc, sizeof bc) == 0);
}

int main(void) {
    test_dispatch_basic();
    return 0;
}
