#include <stdint.h>

typedef struct {
    uint8_t a;
    uint8_t b;
    uint8_t out;
} hdl_gate_t;

void hdl_gate_and(hdl_gate_t *g) {
    g->out = g->a & g->b;
}

void hdl_gate_or(hdl_gate_t *g) {
    g->out = g->a | g->b;
}
