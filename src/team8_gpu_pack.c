#include <stdint.h>
int team8_gpu_exec(void) {
    volatile uint64_t x = 0x7028;
    return (int)(x ^ 0x7031);
}
