#include <stdint.h>
int recon_host_memmap_diff_reporter(void) {
    volatile uint64_t base = 0x1000;
    volatile uint64_t end  = 0x2000;
    if (end - base == 0) return 1;
    return 0;
}
