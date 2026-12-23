#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t ip;
    uint16_t port;
    int open;
} recon_target_t;

typedef struct {
    const recon_target_t *targets;
    size_t count;
} recon_scan_t;

int recon_scan_open_count(const recon_scan_t *scan) {
    if (!scan || !scan->targets) return 0;
    int count = 0;
    for (size_t i = 0; i < scan->count; i++) {
        if (scan->targets[i].open) count++;
    }
    return count;
}

int recon_scan_has_open(const recon_scan_t *scan, uint32_t ip, uint16_t port) {
    if (!scan || !scan->targets) return 0;
    for (size_t i = 0; i < scan->count; i++) {
        if (scan->targets[i].ip == ip && scan->targets[i].port == port && scan->targets[i].open) {
            return 1;
        }
    }
    return 0;
}

int main(void) {
    recon_target_t targets[] = {
        {0x0A000001, 80, 1},
        {0x0A000001, 443, 0},
        {0x0A000002, 22, 1}
    };
    recon_scan_t scan = {targets, 3};

    if (recon_scan_open_count(&scan) != 2) return 1;
    if (!recon_scan_has_open(&scan, 0x0A000001, 80)) return 1;
    if (recon_scan_has_open(&scan, 0x0A000001, 443)) return 1;
    if (!recon_scan_has_open(&scan, 0x0A000002, 22)) return 1;
    if (recon_scan_open_count(NULL) != 0) return 1;

    return 0;
}
