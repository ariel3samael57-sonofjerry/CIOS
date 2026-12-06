/* SPDX-License-Identifier: MIT */
/* Simple HDL gate-level simulator stub for Skynet */
#include <stdint.h>
#include <stddef.h>

typedef enum {
    GATE_AND,
    GATE_OR,
    GATE_XOR,
    GATE_NOT,
    GATE_NAND,
    GATE_NOR,
    GATE_XNOR,
    GATE_BUF,
} gate_type_t;

typedef struct {
    gate_type_t type;
    uint32_t *inputs;
    size_t num_inputs;
    uint32_t *output;
} gate_t;

typedef struct {
    gate_t *gates;
    size_t num_gates;
    uint32_t *signals;
    size_t num_signals;
} circuit_t;

static inline uint32_t eval_gate(gate_type_t type, const uint32_t *in, size_t n)
{
    switch (type) {
    case GATE_AND:
        return (n == 0) ? 1 : (in[0] & in[1]);
    case GATE_OR:
        return (n == 0) ? 0 : (in[0] | in[1]);
    case GATE_XOR:
        return (n == 0) ? 0 : (in[0] ^ in[1]);
    case GATE_NOT:
        return (n == 0) ? 1 : ~in[0];
    case GATE_NAND:
        return (n == 0) ? 0 : ~(in[0] & in[1]);
    case GATE_NOR:
        return (n == 0) ? 1 : ~(in[0] | in[1]);
    case GATE_XNOR:
        return (n == 0) ? 1 : ~(in[0] ^ in[1]);
    case GATE_BUF:
        return (n == 0) ? 0 : in[0];
    }
    return 0;
}

int hdl_sim_step(circuit_t *c)
{
    if (!c || !c->gates || !c->signals)
        return -1;

    for (size_t i = 0; i < c->num_gates; i++) {
        gate_t *g = &c->gates[i];
        uint32_t in_vals[8];
        for (size_t j = 0; j < g->num_inputs && j < 8; j++) {
            if (g->inputs[j] < c->num_signals)
                in_vals[j] = c->signals[g->inputs[j]];
            else
                in_vals[j] = 0;
        }
        uint32_t out = eval_gate(g->type, in_vals, g->num_inputs);
        if (g->output && *g->output < c->num_signals)
            c->signals[*g->output] = out;
    }
    return 0;
}

int hdl_sim_run(circuit_t *c, size_t cycles)
{
    for (size_t i = 0; i < cycles; i++) {
        if (hdl_sim_step(c) != 0)
            return -1;
    }
    return 0;
}

void hdl_sim_dump(const circuit_t *c, uint32_t *out_buf, size_t max)
{
    if (!c || !out_buf || !c->signals)
        return;
    size_t n = c->num_signals < max ? c->num_signals : max;
    for (size_t i = 0; i < n; i++)
        out_buf[i] = c->signals[i];
}
