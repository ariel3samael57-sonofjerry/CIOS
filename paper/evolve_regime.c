#include <stdint.h>

double regime_switch_penalty(uint32_t prev, uint32_t curr) {
    if (prev != curr) {
        return 0.05;
    }
    return 0.0;
}
