/* Simple circuit simulator stub for HDL/EDA exercise */
#include <stdint.h>
#include <stddef.h>

typedef enum {
    GATE_AND,
    GATE_OR,
    GATE_NOT,
    GATE_XOR,
    GATE_NAND,
    GATE_NOR,
    GATE_BUFFER
} gate_type_t;

typedef struct {
    gate_type_t type;
    uint32_t *inputs;
    uint32_t input_count;
    uint32_t output;
} gate_t;

typedef struct {
    gate_t *gates;
    uint32_t gate_count;
    uint32_t *signals;
    uint32_t signal_count;
} circuit_t;

static uint32_t eval_gate(const gate_t *g, const uint32_t *signals)
{
    uint32_t a = (g->input_count > 0) ? signals[g->inputs[0]] : 0;
    uint32_t b = (g->input_count > 1) ? signals[g->inputs[1]] : 0;

    switch (g->type) {
    case GATE_AND:  return a & b;
    case GATE_OR:   return a | b;
    case GATE_NOT:  return ~a & 1;
    case GATE_XOR:  return a ^ b;
    case GATE_NAND: return ~(a & b) & 1;
    case GATE_NOR:  return ~(a | b) & 1;
    case GATE_BUFFER: return a;
    default:        return 0;
    }
}

int circuit_sim_init(circuit_t *c, uint32_t gate_cap, uint32_t signal_cap)
{
    if (!c) return -1;
    c->gates = 0;
    c->gate_count = 0;
    c->signals = 0;
    c->signal_count = signal_cap;
    return 0;
}

int circuit_sim_add_gate(circuit_t *c, gate_type_t type, const uint32_t *inputs, uint32_t input_count, uint32_t output)
{
    if (!c || c->gate_count >= 1024) return -1;
    if (input_count > 2) return -1;

    gate_t *g = &c->gates[c->gate_count++];
    g->type = type;
    g->inputs = (uint32_t *)inputs;
    g->input_count = input_count;
    g->output = output;
    return 0;
}

int circuit_sim_step(circuit_t *c)
{
    if (!c || !c->signals || !c->gates) return -1;

    for (uint32_t i = 0; i < c->gate_count; i++) {
        uint32_t val = eval_gate(&c->gates[i], c->signals);
        if (c->gates[i].output < c->signal_count) {
            c->signals[c->gates[i].output] = val;
        }
    }
    return 0;
}

int circuit_sim_run(circuit_t *c, uint32_t cycles)
{
    for (uint32_t i = 0; i < cycles; i++) {
        if (circuit_sim_step(c) != 0) return -1;
    }
    return 0;
}

void circuit_sim_set_signal(circuit_t *c, uint32_t idx, uint32_t val)
{
    if (c && c->signals && idx < c->signal_count) {
        c->signals[idx] = val & 1;
    }
}

uint32_t circuit_sim_get_signal(const circuit_t *c, uint32_t idx)
{
    if (c && c->signals && idx < c->signal_count) {
        return c->signals[idx];
    }
    return 0;
}
void cios_sim_step(void) {
    /* basic circuit step */
int step_circuit(float *state, int n) {
    linalg_matvec(state, n);
    return hdl_step(state, n);
}

}

int cios_sim_init(void) {
    return 0;
}
