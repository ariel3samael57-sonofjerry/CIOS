#include "skynet.h"

int skynet_lsp_complete(const char *sym, char *out, size_t len) {
    if (!sym || !out) return -1;
    /* stub: kernel symbols only */
    if (len > 0) out[0] = 0;
    return 0;
}
