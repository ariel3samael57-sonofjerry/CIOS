#include <stdint.h>

typedef struct {
    uint8_t a;
    uint8_t b;
    uint8_t out;
} hdl_gate_t;

void hdl_and(hdl_gate_t *g) {
    g->out = g->a & g->b;
}

void hdl_or(hdl_gate_t *g) {
    g->out = g->a | g->b;
}

void hdl_xor(hdl_gate_t *g) {
    g->out = g->a ^ g->b;
}

void hdl_not(hdl_gate_t *g) {
    g->out = ~g->a & 1;
}

void hdl_nand(hdl_gate_t *g) {
    g->out = ~(g->a & g->b) & 1;
}

void hdl_nor(hdl_gate_t *g) {
    g->out = ~(g->a | g->b) & 1;
}

void hdl_buf(hdl_gate_t *g) {
    g->out = g->a;
}

void hdl_mux(hdl_gate_t *g, uint8_t sel, uint8_t d0, uint8_t d1) {
    g->out = sel ? d1 : d0;
}

void hdl_latch(hdl_gate_t *g, uint8_t clk, uint8_t d) {
    if (clk) {
        g->out = d;
    }
}
