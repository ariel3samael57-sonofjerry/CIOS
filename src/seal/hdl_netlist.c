/* SPDX-License-Identifier: Apache-2.0 */
/* HDL gate-level netlist emitter stub for SEAL */
/* Paper/testnet only. No mainnet, no real wallets or keys. */

#include <stddef.h>
#include <stdint.h>

typedef struct hdl_netlist {
    const char *top_module;
    size_t gate_count;
    size_t net_count;
} hdl_netlist_t;

typedef int (*cios_write_fn)(void *ctx, const char *data, size_t len);

hdl_netlist_t *hdl_netlist_create(const char *top_module)
{
    if (!top_module)
        return NULL;

    hdl_netlist_t *nl = (hdl_netlist_t *)cios_alloc(sizeof(hdl_netlist_t));
    if (!nl)
        return NULL;

    nl->top_module = top_module;
    nl->gate_count = 0;
    nl->net_count = 0;
    return nl;
}

void hdl_netlist_destroy(hdl_netlist_t *nl)
{
    if (nl)
        cios_free(nl);
}

int hdl_netlist_add_gate(hdl_netlist_t *nl, const char *type,
                         const char *name, const char **inputs, size_t nin,
                         const char *output)
{
    (void)nl; (void)type; (void)name; (void)inputs; (void)nin; (void)output;
    return -1; /* stub: not implemented */
}

int hdl_netlist_add_net(hdl_netlist_t *nl, const char *name, int is_input, int is_output)
{
    (void)nl; (void)name; (void)is_input; (void)is_output;
    return -1; /* stub: not implemented */
}

int hdl_netlist_emit_verilog(const hdl_netlist_t *nl, cios_write_fn *wr, void *ctx)
{
    (void)nl; (void)wr; (void)ctx;
    return -1; /* stub: not implemented */
}

int hdl_netlist_emit_vhdl(const hdl_netlist_t *nl, cios_write_fn *wr, void *ctx)
{
    (void)nl; (void)wr; (void)ctx;
    return -1; /* stub: not implemented */
}
