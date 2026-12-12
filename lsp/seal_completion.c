static const char *seal_kw[] = {"seal","import","export",0};
int lsp_complete_seal(const char *p, char *out, int n) {
  for (int i=0; seal_kw[i]; i++) if (!strncmp(p,seal_kw[i],strlen(p))) { strncpy(out,seal_kw[i],n); return 1; }
  return 0;
}
#include "lsp.h"

void lsp_add_seal_keywords(void) {
    lsp_add_completion("SEAL");
    lsp_add_completion("SEAL_SET");
}
