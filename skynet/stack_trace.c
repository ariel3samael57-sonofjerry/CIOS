#include "skynet.h"

void skynet_print_stack_trace(void) {
    uintptr_t *fp = __builtin_frame_address(0);
    for (int i = 0; i < 8 && fp; i++) {
        skynet_kprintf("frame %d: %p\n", i, fp[1]);
        fp = (uintptr_t *)fp[0];
    }
}
