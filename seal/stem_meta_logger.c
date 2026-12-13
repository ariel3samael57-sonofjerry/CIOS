#include <stdint.h>

struct stem_meta {
    uint64_t run_id;
    uint32_t kit_id;
    uint32_t flags;
};

static struct stem_meta meta_log[16];
static uint32_t meta_idx;

void stem_meta_log(uint64_t run_id, uint32_t kit_id, uint32_t flags) {
    if (meta_idx >= 16) meta_idx = 0;
    meta_log[meta_idx].run_id = run_id;
    meta_log[meta_idx].kit_id = kit_id;
    meta_log[meta_idx].flags = flags;
    meta_idx++;
}
