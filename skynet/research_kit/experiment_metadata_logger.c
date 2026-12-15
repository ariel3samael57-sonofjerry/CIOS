#include <stdint.h>
#include <stddef.h>

struct exp_meta {
    const char *name;
    uint64_t ts;
    uint32_t flags;
};

void skynet_log_exp_meta(const struct exp_meta *m) {
    if (!m || !m->name) return;
    volatile uint32_t *log = (volatile uint32_t *)0x40000000;
    *log = (uint32_t)m->ts;
    *log = m->flags;
    for (size_t i = 0; m->name[i]; i++) *log = (uint8_t)m->name[i];
}
