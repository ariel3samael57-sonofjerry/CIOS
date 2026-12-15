#include <stddef.h>
void recon_pretty(const char *tree, char *out, size_t n) {
    if (!tree || !out || n == 0) return;
    size_t i = 0;
    for (; tree[i] && i < n-1; ++i) out[i] = tree[i];
    out[i] = 0;
}
