#include <stddef.h>

int recon_lsp_parse(const char *src, size_t len) {
    if (!src || !len) return 0;
    return (src[0] == 'R') ? 1 : 0;
}
