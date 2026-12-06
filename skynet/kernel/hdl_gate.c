/*
 * CIOS Skynet Kernel - HDL Gate-Level Primitives (ENGRES)
 * Freestanding C11. No libc.
 * Paper/Testnet only.
 */

#include <stdint.h>

typedef enum {
    GATE_AND = 0,
    GATE_OR,
    GATE_XOR,
    GATE_NAND,
    GATE_NOR,
    GATE_XNOR,
    GATE_BUF,
    GATE_INV
} gate_type_t;

typedef struct {
    gate_type_t type;
    uint8_t in_count;
    uint8_t out_count;
    uint8_t delay_ns;
    const char *name;
} gate_def_t;

static const gate_def_t gate_defs[] = {
    { GATE_AND,  2, 1, 1, "AND"  },
    { GATE_OR,   2, 1, 1, "OR"   },
    { GATE_XOR,  2, 1, 2, "XOR"  },
    { GATE_NAND, 2, 1, 1, "NAND" },
    { GATE_NOR,  2, 1, 1, "NOR"  },
    { GATE_XNOR, 2, 1, 2, "XNOR" },
    { GATE_BUF,  1, 1, 1, "BUF"  },
    { GATE_INV,  1, 1, 1, "INV"  }
};

const gate_def_t *hdl_gate_get_def(gate_type_t type) {
    if (type >= GATE_INV) return 0;
    return &gate_defs[type];
}

uint8_t hdl_gate_eval(gate_type_t type, uint8_t a, uint8_t b) {
    switch (type) {
        case GATE_AND:  return a & b;
        case GATE_OR:   return a | b;
        case GATE_XOR:  return a ^ b;
        case GATE_NAND: return ~(a & b) & 1;
        case GATE_NOR:  return ~(a | b) & 1;
        case GATE_XNOR: return ~(a ^ b) & 1;
        case GATE_BUF:  return a;
        case GATE_INV:  return ~a & 1;
        default:        return 0;
    }
}
