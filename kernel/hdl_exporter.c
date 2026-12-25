// Basic gate-level timing for AI language HDL exporter
// No external dependencies, freestanding C11

// Gate types enumeration
typedef enum {
    GATE_AND,
    GATE_OR,
    GATE_NOT,
    GATE_NAND,
    GATE_NOR,
    GATE_XOR,
    GATE_XNOR,
    GATE_BUF
} gate_type_t;

// Fixed gate delays in picoseconds (example values)
static const unsigned int gate_delay_ps[] = {
    [GATE_AND]  = 30,
    [GATE_OR]   = 30,
    [GATE_NOT]  = 10,
    [GATE_NAND] = 35,
    [GATE_NOR]  = 35,
    [GATE_XOR]  = 45,
    [GATE_XNOR] = 45,
    [GATE_BUF]  = 5
};

// Compute output arrival time given gate type and max input arrival time
static unsigned int gate_output_time(gate_type_t type, unsigned int max_input_ps) {
    // In freestanding environment, assume inputs are valid enum values
    unsigned int delay = gate_delay_ps[(unsigned int)type];
    return max_input_ps + delay;
}

// Example struct for a gate instance (could be expanded)
typedef struct {
    gate_type_t type;
    unsigned int input_arrival_ps; // maximum arrival time of inputs
    unsigned int output_arrival_ps; // computed output time
} gate_instance_t;

// Initialize gate instance and compute its output timing
static void gate_init(gate_instance_t *g, gate_type_t type, unsigned int input_ps) {
    g->type = type;
    g->input_arrival_ps = input_ps;
    g->output_arrival_ps = gate_output_time(type, input_ps);
}

// Exported API: compute timing for a gate
unsigned int hdl_gate_timing(gate_type_t type, unsigned int max_input_ps) {
    return gate_output_time(type, max_input_ps);
}

