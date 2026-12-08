/* SPDX-License-Identifier: MIT */
/* HDL gate-level netlist exporter stub */

#include <stddef.h>
#include <stdint.h>

struct seal_module;
struct seal_netlist;

/* Opaque handle for netlist exporter context */
struct seal_netlist_exporter;

/* Create a netlist exporter context */
struct seal_netlist_exporter *seal_netlist_exporter_create(void)
{
    return NULL;
}

/* Destroy a netlist exporter context */
void seal_netlist_exporter_destroy(struct seal_netlist_exporter *ctx)
{
    (void)ctx;
}

/* Export a SEAL module to gate-level HDL netlist */
int seal_netlist_export_hdl(const struct seal_module *mod,
                            const struct seal_netlist_exporter *ctx,
                            char *buf, size_t bufsz, size_t *out_len)
{
    (void)mod;
    (void)ctx;
    (void)buf;
    (void)bufsz;
    if (out_len)
        *out_len = 0;
    return -1; /* ENOSYS */
}
