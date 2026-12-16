#include "lsp.h"

static const char *seal_items[] = {
    "fn", "let", "if", "else", "match", "type", "impl", "use", "mod"
};

int lsp_seal_complete(const char *prefix, char **out, int max) {
    int n = 0;
    for (int i = 0; i < 9 && n < max; i++)
        if (strncmp(seal_items[i], prefix, strlen(prefix)) == 0)
            out[n++] = (char*)seal_items[i];
    return n;
}
