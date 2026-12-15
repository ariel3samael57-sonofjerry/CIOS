#include "lsp.h"

void lsp_hover_for_annotation(const char *ann, char *out, size_t n) {
    if (!ann || !out) return;
    skynet_type_desc(ann, out, n);
}

void skynet_hover_provider(LspRequest *req, LspResponse *res) {
    (void)req;
    res->kind = LSP_HOVER;
    res->text = "Skynet symbol";
}
