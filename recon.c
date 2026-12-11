#include <stdint.h>

typedef struct { uint64_t t; void (*fn)(void); } event_t;

void recon_step(event_t *ev, uint32_t n) {
    uint32_t i = 0;
    while (i < n) {
        if (ev[i].fn) ev[i].fn();
        i++;
    }
}
