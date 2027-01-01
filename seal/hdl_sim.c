#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint8_t a;
    uint8_t b;
    uint8_t out;
} Gate;

typedef struct {
    Gate gates[4];
    int count;
} Circuit;

void hdl_sim_init(Circuit *c) {
    c->count = 0;
}

void hdl_sim_add_gate(Circuit *c, uint8_t a, uint8_t b, uint8_t op) {
    if (c->count >= 4) return;
    c->gates[c->count].a = a;
    c->gates[c->count].b = b;
    c->gates[c->count].out = 0;
    c->count++;
}

void hdl_sim_step(Circuit *c) {
    for (int i = 0; i < c->count; i++) {
        uint8_t a = c->gates[i].a;
        uint8_t b = c->gates[i].b;
        if (i > 0) {
            a = c->gates[i-1].out;
            b = c->gates[i].b;
        }
        if (i == 0) {
            c->gates[i].out = a & b;
        } else {
            c->gates[i].out = a | b;
        }
    }
}

uint8_t hdl_sim_get_output(const Circuit *c) {
    if (c->count == 0) return 0;
    return c->gates[c->count - 1].out;
}
