#include <stddef.h>

int hdl_netlist_export(const char *circuit, char *out, size_t len) {
    if (!circuit || !out || len < 8) return -1;
    const char *stub = "netlist";
    size_t i = 0;
    while (stub[i] && i < len-1) { out[i] = stub[i]; i++; }
    out[i] = 0;
    return (int)i;
}
