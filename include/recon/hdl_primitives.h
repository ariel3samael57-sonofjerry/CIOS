#ifndef RECON_HDL_PRIMITIVES_H
#define RECON_HDL_PRIMITIVES_H

#include <stdint.h>
#include <stddef.h>

typedef enum {
    RECON_GATE_AND,
    RECON_GATE_OR,
    RECON_GATE_XOR,
    RECON_GATE_NAND,
    RECON_GATE_NOR,
    RECON_GATE_XNOR,
    RECON_GATE_NOT,
    RECON_GATE_BUF,
    RECON_GATE_MUX2,
    RECON_GATE_DFF,
    RECON_GATE_DLATCH,
} recon_gate_type_t;

typedef struct {
    recon_gate_type_t type;
    const char *name;
    uint32_t num_inputs;
    uint32_t num_outputs;
    uint32_t delay_ps;
} recon_gate_def_t;

typedef struct recon_net_s recon_net_t;
typedef struct recon_inst_s recon_inst_t;

struct recon_net_s {
    uint32_t id;
    uint32_t width;
    const char *name;
    recon_inst_t *driver;
    recon_inst_t **loads;
    uint32_t num_loads;
};

struct recon_inst_s {
    uint32_t id;
    const recon_gate_def_t *gate_def;
    recon_net_t **inputs;
    recon_net_t **outputs;
    void *params;
};

const recon_gate_def_t *recon_gate_lookup(recon_gate_type_t type);
recon_inst_t *recon_inst_create(const recon_gate_def_t *gate_def,
                                recon_net_t **inputs, uint32_t num_inputs,
                                recon_net_t **outputs, uint32_t num_outputs);
void recon_inst_destroy(recon_inst_t *inst);
recon_net_t *recon_net_create(uint32_t width, const char *name);
void recon_net_destroy(recon_net_t *net);
int recon_net_connect(recon_net_t *net, recon_inst_t *inst, uint32_t port_idx, int is_input);

#endif

