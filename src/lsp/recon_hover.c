#include "lsp.h"

void recon_hover(const char *uri, uint32_t line, uint32_t col, char *out, size_t outsz)
{
	(void)uri; (void)line; (void)col;
	if (outsz) out[0] = 0;
}
