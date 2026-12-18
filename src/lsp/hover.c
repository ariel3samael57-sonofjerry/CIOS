#include <stddef.h>

void lsp_hover_skynet(const char *kw) {
    (void)kw;
    /* stub: Skynet keyword hover */
}

struct hover_result {
    const char *contents;
};

struct hover_result lsp_hover(const char *uri, size_t line, size_t col) {
    struct hover_result r = {0};
    if (uri && line < 1000) r.contents = "hover";
    return r;
}
#include "lsp.h"

void lsp_hover_provider(const char *uri, int line, int col) {
    (void)uri; (void)line; (void)col;
    /* AI lang type skeleton */
}
