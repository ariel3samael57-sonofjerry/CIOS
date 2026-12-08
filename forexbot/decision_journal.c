#include <stdint.h>

struct gate_eval {
    uint64_t ts;
    uint32_t gate_id;
    int32_t result;
};

static void log_gate(struct gate_eval *e) {
    /* structured log stub */
    (void)e;
}
