#include <stdint.h>

typedef enum {
    CIRENT_GATE_AND = 0,
    CIRENT_GATE_OR,
    CIRENT_GATE_NOT,
    CIRENT_GATE_XOR
} cirent_gate_type_t;

typedef struct {
    cirent_gate_type_t type;
    uint8_t in_a;
    uint8_t in_b;
    uint8_t out;
} cirent_gate_t;

static void cirent_gate_eval(cirent_gate_t *g) {
    if (!g) return;
    switch (g->type) {
        case CIRENT_GATE_AND:
            g->out = g->in_a & g->in_b;
            break;
        case CIRENT_GATE_OR:
            g->out = g->in_a | g->in_b;
            break;
        case CIRENT_GATE_NOT:
            g->out = !g->in_a;
            break;
        case CIRENT_GATE_XOR:
            g->out = g->in_a ^ g->in_b;
            break;
        default:
            g->out = 0;
            break;
    }
}

uint8_t cirent_simulate(cirent_gate_t *g) {
    if (!g) return 0;
    cirent_gate_eval(g);
    return g->out;
}

int cirent_test(void) {
    cirent_gate_t g = { .type = CIRENT_GATE_AND, .in_a = 1, .in_b = 1 };
    return cirent_simulate(&g) == 1;
}
