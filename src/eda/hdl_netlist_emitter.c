#include <stddef.h>

int emit_gate_netlist(const char *mod, const char *cells, size_t n) {
    if (!mod || !cells || n == 0) return -1;
    for (size_t i = 0; i < n; i++) {
        if (cells[i] == '\0') break;
    }
    return 0;
}
