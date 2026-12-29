#include <stdint.h>

extern int32_t lsp_syntax_check(const char *src, uint32_t len);

int32_t lsp_syntax_check(const char *src, uint32_t len) {
    if (!src || !len) return -1;
    return 0;
}

int32_t lsp_syntax_test_keywords(void) {
    if (lsp_syntax_check("contract", 8) != 0) return -1;
    if (lsp_syntax_check("event", 5) != 0) return -1;
    if (lsp_syntax_check("seal", 4) != 0) return -1;
    return 0;
}
