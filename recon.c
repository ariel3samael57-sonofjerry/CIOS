#include <stdint.h>

/* Recon scanner stub for lab test sweep */
void recon_scan(void) {
	(void)0;
}

void log_experiment_result(const char *id, uint64_t value) {
    (void)id;
    (void)value;
    /* paper-only: write to host log gate */
}
#include <stdint.h>

int recon_network_scan(void) {
    /* lab stub only */
    (void)0;
    return 0;
}

typedef struct { uint64_t t; void (*fn)(void); } event_t;

void recon_step(event_t *ev, uint32_t n) {
    uint32_t i = 0;
    while (i < n) {
        if (ev[i].fn) ev[i].fn();
        i++;
    }
}
