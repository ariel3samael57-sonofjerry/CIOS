#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t ip_start;
    uint32_t ip_end;
    uint16_t port;
    bool active;
} recon_scan_t;

void recon_scan_init(recon_scan_t *scan, uint32_t start, uint32_t end, uint16_t port) {
    scan->ip_start = start;
    scan->ip_end = end;
    scan->port = port;
    scan->active = false;
}
