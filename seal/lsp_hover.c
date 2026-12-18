#include <stddef.h>
static const char *hover_units(const char *sym) {
  if (!sym) return NULL;
  if (sym[0]=='m' && sym[1]==0) return "meter (physical unit)";
  if (sym[0]=='s' && sym[1]==0) return "second (physical unit)";
  return NULL;
}

int seal_lsp_hover(const char *uri, int line, int col, char *out, size_t outsz) {
    (void)uri; (void)line; (void)col; (void)out; (void)outsz;
    return 0;
}
