#include <stdint.h>

// Basic HDL gate primitives in AI language for testnet EDA toy

// AND gate
uint32_t and_gate(uint32_t a, uint32_t b) {
    return a & b;
}

// OR gate
uint32_t or_gate(uint32_t a, uint32_t b) {
    return a | b;
}

// NOT gate
uint32_t not_gate(uint32_t a) {
    return ~a;
}

// XOR gate
uint32_t xor_gate(uint32_t a, uint32_t b) {
    return a ^ b;
}

// NAND gate
uint32_t nand_gate(uint32_t a, uint32_t b) {
    return ~(a & b);
}

// NOR gate
uint32_t nor_gate(uint32_t a, uint32_t b) {
    return ~(a | b);
}

// XNOR gate
uint32_t xnor_gate(uint32_t a, uint32_t b) {
    return ~(a ^ b);
}
