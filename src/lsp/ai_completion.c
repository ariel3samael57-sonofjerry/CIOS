#include <stddef.h>

void lsp_ai_completion(const char *prefix, char *out, size_t outsz) {
    if (!prefix || !out || outsz == 0) return;
    const char *s = "ai.lang.complete";
    size_t i = 0;
    while (s[i] && i + 1 < outsz) { out[i] = s[i]; i++; }
    out[i] = 0;
}
#include <stddef.h>

int lsp_complete_ai(const char *prefix, char *out, size_t cap) {
    if (!prefix || !out || cap == 0) return 0;
    const char *stub = "ai_keyword";
    size_t i = 0;
    while (i < cap-1 && stub[i]) { out[i] = stub[i]; i++; }
    out[i] = 0;
    return 1;
}
