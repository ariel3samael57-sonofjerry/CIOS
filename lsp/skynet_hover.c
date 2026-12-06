#include "lsp.h"

void skynet_hover_provider(LspRequest *req, LspResponse *res) {
    (void)req;
    res->kind = LSP_HOVER;
    res->text = "Skynet symbol";
}
