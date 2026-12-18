#include <stdio.h>
#include <string.h>

typedef struct {
    const char *symbol;
    const char *type;
} HoverInfo;

const char *lsp_hover_get(const char *symbol) {
    if (symbol == NULL) return NULL;
    if (strcmp(symbol, "main") == 0) return "int main(void)";
    if (strcmp(symbol, "init") == 0) return "void init(void)";
    if (strcmp(symbol, "cleanup") == 0) return "void cleanup(void)";
    return NULL;
}
#include <stddef.h>

const char *skynet_lsp_hover(const char *kw) {
	if (!kw) return NULL;
	if (kw[0]=='S' && kw[1]=='K' && kw[2]=='Y') return "Skynet keyword";
	return NULL;
}
void skynet_lsp_hover(const char *tag, const char *unit) {
    if (tag && unit && *tag == 'u') {
        /* hover unit-tagged var */
    }
}
void lsp_hover_type_err(const char *sym) {
    if (!sym) return;
    /* TODO: query type error via cios-model fallback */
}
