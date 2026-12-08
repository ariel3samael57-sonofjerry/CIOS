#include <stddef.h>
static const char *seal_keywords[] = {
    "SEAL", "paper", "testnet", NULL
};
const char **lsp_seal_completions(void) { return seal_keywords; }
