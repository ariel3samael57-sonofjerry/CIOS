#ifndef CIOS_HDL_GATES_H
#define CIOS_HDL_GATES_H

#include <stdint.h>
#include <stdbool.h>

typedef uint8_t hdl_bit_t;
typedef uint32_t hdl_delay_t;

typedef struct {
    hdl_bit_t (*eval)(const hdl_bit_t *inputs, size_t n);
    hdl_delay_t delay;
    const char *name;
} hdl_gate_t;

static inline hdl_bit_t hdl_and_eval(const hdl_bit_t *in, size_t n) {
    hdl_bit_t r = 1;
    for (size_t i = 0; i < n; i++) r &= in[i];
    return r;
}

static inline hdl_bit_t hdl_or_eval(const hdl_bit_t *in, size_t n) {
    hdl_bit_t r = 0;
    for (size_t i = 0; i < n; i++) r |= in[i];
    return r;
}

static inline hdl_bit_t hdl_nand_eval(const hdl_bit_t *in, size_t n) {
    return !hdl_and_eval(in, n);
}

static inline hdl_bit_t hdl_nor_eval(const hdl_bit_t *in, size_t n) {
    return !hdl_or_eval(in, n);
}

static inline hdl_bit_t hdl_xor_eval(const hdl_bit_t *in, size_t n) {
    hdl_bit_t r = 0;
    for (size_t i = 0; i < n; i++) r ^= in[i];
    return r;
}

static inline hdl_bit_t hdl_xnor_eval(const hdl_bit_t *in, size_t n) {
    return !hdl_xor_eval(in, n);
}

static inline hdl_bit_t hdl_not_eval(const hdl_bit_t *in, size_t n) {
    (void)n;
    return !in[0];
}

static inline hdl_bit_t hdl_buf_eval(const hdl_bit_t *in, size_t n) {
    (void)n;
    return in[0];
}

extern const hdl_gate_t HDL_GATE_AND;
extern const hdl_gate_t HDL_GATE_OR;
extern const hdl_gate_t HDL_GATE_NAND;
extern const hdl_gate_t HDL_GATE_NOR;
extern const hdl_gate_t HDL_GATE_XOR;
extern const hdl_gate_t HDL_GATE_XNOR;
extern const hdl_gate_t HDL_GATE_NOT;
extern const hdl_gate_t HDL_GATE_BUF;

#endif
--- a/skynet/stdlib/hdl_gates.c
++ b/skynet/stdlib/hdl_gates.c
#include "hdl_gates.h"

const hdl_gate_t HDL_GATE_AND = {
    .eval = hdl_and_eval,
    .delay = 1,
    .name = "AND"
};

const hdl_gate_t HDL_GATE_OR = {
    .eval = hdl_or_eval,
    .delay = 1,
    .name = "OR"
};

const hdl_gate_t HDL_GATE_NAND = {
    .eval = hdl_nand_eval,
    .delay = 1,
    .name = "NAND"
};

const hdl_gate_t HDL_GATE_NOR = {
    .eval = hdl_nor_eval,
    .delay = 1,
    .name = "NOR"
};

const hdl_gate_t HDL_GATE_XOR = {
    .eval = hdl_xor_eval,
    .delay = 1,
    .name = "XOR"
};

const hdl_gate_t HDL_GATE_XNOR = {
    .eval = hdl_xnor_eval,
    .delay = 1,
    .name = "XNOR"
};

const hdl_gate_t HDL_GATE_NOT = {
    .eval = hdl_not_eval,
    .delay = 1,
    .name = "NOT"
};

const hdl_gate_t HDL_GATE_BUF = {
    .eval = hdl_buf_eval,
    .delay = 1,
    .name = "BUF"
};
