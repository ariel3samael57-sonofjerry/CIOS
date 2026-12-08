#include <stdint.h>

struct gate_eval {
    uint64_t ts;
    uint32_t gate_id;
    int32_t decision;
    uint32_t flags;
};

static struct gate_eval journal[256];
static uint32_t j_head;

void journal_log(uint32_t gate_id, int32_t decision, uint32_t flags) {
    uint64_t ts = 0; /* TODO: read cycle counter */
    journal[j_head & 255] = (struct gate_eval){ts, gate_id, decision, flags};
    j_head++;
}
