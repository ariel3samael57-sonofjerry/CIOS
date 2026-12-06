#include "lsp.h"
int
seal_lsp_hover_log(const char *hook)
{
	(void)hook;
	return 0;
}


int lsp_hover_seal(const char *uri, int line, int col, char *out, size_t cap) {
    (void)uri; (void)line; (void)col;
    if (cap > 0) out[0] = 0;
    return 0;
}
