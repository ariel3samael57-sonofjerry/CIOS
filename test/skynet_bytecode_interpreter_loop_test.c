#include "skynet.h"
#include <assert.h>

int main(void) {
    uint8_t code[] = {0x01, 0x02, 0x00};
    skynet_state_t s = {0};
    int rc = skynet_interp_loop(&s, code, sizeof(code));
    assert(rc == 0);
    assert(s.pc == 3);
    return 0;
}
