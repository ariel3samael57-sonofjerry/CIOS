#include <stddef.h>

void skynet_hdl_emit_netlist(const char *gates, size_t n)
{
	(void)gates;
	(void)n;
	/* stub: gate-level netlist emitter */
}
#include "cios.h"

/* ENGRES stub: gate-level netlist emitter (paper only) */
int hdl_emit_netlist(const char *model, const char *gates) {
    if (!model || !gates) return -1;
    /* TODO: emit to Skynet drive, no mainnet */
    return 0;
}
