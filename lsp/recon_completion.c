#include <stddef.h>
int recon_complete(const char *prefix, char *out, size_t cap) {
    if (!prefix || !out || cap == 0) return 0;
    const char *c = "recon";
    size_t i = 0;
    while (prefix[i] && c[i] && i < cap-1) { out[i] = c[i]; i++; }
    out[i] = 0;
    return i > 0;
}
