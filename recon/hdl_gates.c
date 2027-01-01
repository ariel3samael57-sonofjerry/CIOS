#include <stdint.h>

typedef uint8_t bit_t;

static bit_t gate_and(bit_t a, bit_t b) {
    return a & b;
}

static bit_t gate_or(bit_t a, bit_t b) {
    return a | b;
}

static bit_t gate_xor(bit_t a, bit_t b) {
    return a ^ b;
}

static bit_t gate_not(bit_t a) {
    return a ^ 1;
}

static bit_t gate_nand(bit_t a, bit_t b) {
    return gate_not(gate_and(a, b));
}

static bit_t gate_nor(bit_t a, bit_t b) {
    return gate_not(gate_or(a, b));
}

static bit_t gate_xnor(bit_t a, bit_t b) {
    return gate_not(gate_xor(a, b));
}

static bit_t gate_buf(bit_t a) {
    return a;
}

static bit_t gate_mux(bit_t sel, bit_t d0, bit_t d1) {
    return (sel & d1) | (gate_not(sel) & d0);
}

static bit_t gate_latch_d(bit_t clk, bit_t d, bit_t q) {
    return clk ? d : q;
}

static bit_t gate_latch_jk(bit_t clk, bit_t j, bit_t k, bit_t q) {
    if (!clk) return q;
    if (j && !k) return 1;
    if (!j && k) return 0;
    return q;
}
