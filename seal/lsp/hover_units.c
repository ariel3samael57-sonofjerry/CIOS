#include "seal_lsp.h"

Hover seal_lsp_hover_units(Token t) {
    if (t.kind != TOK_UNIT) return (Hover){0};
    return (Hover){
        .contents = "unit: " + t.text + "\nSI base or derived",
        .range = t.range
    };
}
