#include <stdint.h>

uint8_t hdl_step_and(uint8_t a, uint8_t b) {
    return a & b;
}

uint8_t hdl_step_or(uint8_t a, uint8_t b) {
    return a | b;
}

uint8_t hdl_step_not(uint8_t a) {
    return ~a & 1;
}
