#include <stdio.h>
#include <string.h>

typedef struct {
    const char *name;
    int line;
} SealSymbol;

static SealSymbol symbols[64];
static int symbol_count = 0;

void seal_lsp_init(void) {
    symbol_count = 0;
}

int seal_lsp_parse(const char *src) {
    if (!src) return -1;
    seal_lsp_init();
    const char *p = src;
    int line = 1;
    while (*p) {
        if (*p == '\n') line++;
        if (*p == 's' && p[1] == 'e' && p[2] == 'a' && p[3] == 'l' && p[4] == ' ') {
            p += 5;
            while (*p == ' ') p++;
            const char *start = p;
            while (*p && *p != ' ' && *p != '\n') p++;
            size_t len = (size_t)(p - start);
            if (len > 0 && len < 32 && symbol_count < 64) {
                char buf[32];
                memcpy(buf, start, len);
                buf[len] = '\0';
                symbols[symbol_count].name = buf;
                symbols[symbol_count].line = line;
                symbol_count++;
            }
        }
        p++;
    }
    return symbol_count;
}

int seal_lsp_get_symbol_count(void) {
    return symbol_count;
}

const char *seal_lsp_get_symbol_name(int index) {
    if (index < 0 || index >= symbol_count) return NULL;
    return symbols[index].name;
}
