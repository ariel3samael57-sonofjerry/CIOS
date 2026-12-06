#include <stddef.h>

/* AI lang Solidity output formatter (testnet only) */
void format_solidity(const char *in, char *out, size_t n) {
    if (!in || !out || n == 0) return;
    /* minimal pass-through for now */
    for (size_t i = 0; i < n-1 && in[i]; ++i) out[i] = in[i];
    out[n-1] = '\0';
}
