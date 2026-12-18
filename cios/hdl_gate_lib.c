#include <stdint.h>

typedef enum {
    GATE_NONE = 0,
    GATE_AND,
    GATE_OR,
    GATE_XOR,
    GATE_NOT,
    GATE_NAND,
    GATE_NOR,
    GATE_BUF
} gate_type_t;

typedef struct {
    gate_type_t type;
    uint8_t in_a;
    uint8_t in_b;
    uint8_t out;
} gate_t;

static inline uint8_t eval_gate(const gate_t *g) {
    switch (g->type) {
        case GATE_AND:  return g->in_a & g->in_b;
        case GATE_OR:   return g->in_a | g->in_b;
        case GATE_XOR:  return g->in_a ^ g->in_b;
        case GATE_NOT:  return !g->in_a;
        case GATE_NAND: return !(g->in_a & g->in_b);
        case GATE_NOR:  return !(g->in_a | g->in_b);
        case GATE_BUF:  return g->in_a;
        default:        return 0;
    }
}

uint8_t hdl_gate_eval(gate_type_t type, uint8_t a, uint8_t b) {
    gate_t g = { .type = type, .in_a = a, .in_b = b };
    return eval_gate(&g);
}

int hdl_gate_selftest(void) {
    if (hdl_gate_eval(GATE_AND, 1, 1) != 1) return -1;
    if (hdl_gate_eval(GATE_AND, 1, 0) != 0) return -1;
    if (hdl_gate_eval(GATE_OR, 0, 1) != 1) return -1;
    if (hdl_gate_eval(GATE_XOR, 1, 1) != 0) return -1;
    if (hdl_gate_eval(GATE_NOT, 0, 0) != 1) return -1;
    if (hdl_gate_eval(GATE_NAND, 1, 1) != 0) return -1;
    if (hdl_gate_eval(GATE_NOR, 0, 0) != 1) return -1;
    if (hdl_gate_eval(GATE_BUF, 1, 0) != 1) return -1;
    return 0;
}
