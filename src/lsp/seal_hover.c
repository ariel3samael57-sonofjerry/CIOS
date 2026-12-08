#include "lsp.h"
int
seal_lsp_hover_log(const char *hook)
    /* stub only; extend per SEAL keywords later */
{
	(void)hook;
	return 0;
}


void seal_lsp_hover(const char *uri, uint32_t line, uint32_t col) {
    (void)uri; (void)line; (void)col;
    /* SEAL hover skeleton */
}
#include "lsp.h"

int lsp_hover_seal(const char *uri, int line, int col, char *out, size_t cap) {
    (void)uri; (void)line; (void)col;
    if (cap > 0) out[0] = 0;
    return 0;
}
