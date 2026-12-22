#include <string.h>
const char *seal_hover(const char *kw) {
  if (!kw) return 0;
  if (!strcmp(kw,"LANG")) return "SEAL language keyword: defines AI lang block";
  if (!strcmp(kw,"SKY")) return "SEAL language keyword: Skynet remote target";
  return 0;
}
#include "lsp.h"

int lsp_hover_seal(const char *sym, char *out, int len) {
    if (sym[0]=='S' && sym[1]=='E' && sym[2]=='A' && sym[3]=='L' && sym[4]==0)
        return lsp_write(out, len, "SEAL: minimal hover");
    return 0;
}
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
