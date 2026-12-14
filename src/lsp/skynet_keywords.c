#include "lsp.h"

void skynet_complete(const char *prefix, completion_list *out) {
    if (!prefix || !out) return;
    if (prefix[0] == 's' && prefix[1] == 'k') {
        out->items[out->count++] = "skynet";
    }
}
