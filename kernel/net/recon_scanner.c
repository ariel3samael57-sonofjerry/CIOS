/* SPDX-License-Identifier: MIT */
/* Recon network-lab scanner stub - freestanding C11 */

#include <stdint.h>
#include <stddef.h>

struct recon_target {
    uint32_t addr;
    uint16_t port;
};

struct recon_result {
    uint32_t addr;
    uint16_t port;
    uint8_t  open;
};

/* Stub: initialize scanner subsystem */
int recon_scanner_init(void)
{
    return 0;
}

/* Stub: scan a single target */
int recon_scan_target(const struct recon_target *tgt, struct recon_result *out)
{
    (void)tgt;
    (void)out;
    return -1; /* ENOTSUP */
}

/* Stub: scan a range of targets */
int recon_scan_range(uint32_t start_addr, uint32_t end_addr,
                     uint16_t port, struct recon_result *results, size_t *count)
{
    (void)start_addr;
    (void)end_addr;
    (void)port;
    (void)results;
    (void)count;
    return -1; /* ENOTSUP */
}

/* Stub: shutdown scanner */
void recon_scanner_fini(void)
{
}
