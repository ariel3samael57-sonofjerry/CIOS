// SEAL Language Server Protocol (LSP) Hover Provider Skeleton
// This file provides a minimal implementation of the hover request handler.
// It is intended for paper-only or testnet use; no external dependencies.

typedef struct {
    unsigned int line;
    unsigned int character;
} Position;

typedef struct {
    const char *contents;
} Hover;

void seal_hover_provider(const char *uri, const Position *pos, Hover *out) {
    (void)uri;
    (void)pos;
    out->contents = "Hover information not implemented.";
}

