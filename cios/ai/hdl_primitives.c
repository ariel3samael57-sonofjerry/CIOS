#include <stdint.h>

typedef enum {
    HDL_GATE_AND = 0,
    HDL_GATE_OR,
    HDL_GATE_XOR,
    HDL_GATE_NOT,
    HDL_GATE_NAND,
    HDL_GATE_NOR,
    HDL_GATE_XNOR
} hdl_gate_type_t;

typedef struct {
    hdl_gate_type_t type;
    uint8_t in_a;
    uint8_t in_b;
    uint8_t out;
} hdl_gate_t;

static uint8_t hdl_eval_gate(const hdl_gate_t *g) {
    switch (g->type) {
        case HDL_GATE_AND:  return g->in_a & g->in_b;
        case HDL_GATE_OR:   return g->in_a | g->in_b;
        case HDL_GATE_XOR:  return g->in_a ^ g->in_b;
        case HDL_GATE_NOT:  return ~g->in_a & 0x01;
        case HDL_GATE_NAND: return ~(g->in_a & g->in_b) & 0x01;
        case HDL_GATE_NOR:  return ~(g->in_a | g->in_b) & 0x01;
        case HDL_GATE_XNOR: return ~(g->in_a ^ g->in_b) & 0x01;
        default:            return 0;
    }
}

int hdl_gate_eval(hdl_gate_t *g) {
    if (!g) return -1;
    g->out = hdl_eval_gate(g);
    return 0;
}

int hdl_gate_init(hdl_gate_t *g, hdl_gate_type_t type, uint8_t a, uint8_t b) {
    if (!g) return -1;
    g->type = type;
    g->in_a = a & 0x01;
    g->in_b = b & 0x01;
    g->out = 0;
    return 0;
}
