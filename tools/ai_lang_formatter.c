#include <stddef.h>
void ai_lang_format(const char *in, char *out, size_t n) {
    if (!in || !out || n == 0) return;
    size_t i = 0;
    for (; in[i] && i < n-1; i++) out[i] = in[i];
    out[i] = 0;
}
