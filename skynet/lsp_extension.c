#include <stdint.h>
#include <stddef.h>

typedef struct {
    const char *name;
    uint32_t offset;
    uint32_t length;
} SkynetSymbol;

typedef struct {
    SkynetSymbol *symbols;
    size_t count;
    size_t capacity;
} SkynetLspContext;

static int skynet_lsp_init(SkynetLspContext *ctx) {
    if (!ctx) return -1;
    ctx->symbols = 0;
    ctx->count = 0;
    ctx->capacity = 0;
    return 0;
}

static int skynet_lsp_add_symbol(SkynetLspContext *ctx, const char *name, uint32_t offset, uint32_t length) {
    if (!ctx || !name) return -1;
    if (ctx->count == ctx->capacity) {
        size_t new_cap = ctx->capacity ? ctx->capacity * 2 : 8;
        SkynetSymbol *new_syms = (SkynetSymbol*)0;
        /* Freestanding C11: no malloc. Caller must provide buffer or use static pool. */
        /* For this stub, we assume a fixed max or external allocator. */
        return -2; /* Out of memory / no allocator */
    }
    ctx->symbols[ctx->count].name = name;
    ctx->symbols[ctx->count].offset = offset;
    ctx->symbols[ctx->count].length = length;
    ctx->count++;
    return 0;
}

const SkynetSymbol *skynet_lsp_find_symbol(SkynetLspContext *ctx, uint32_t pos) {
    if (!ctx) return 0;
    for (size_t i = 0; i < ctx->count; i++) {
        if (pos >= ctx->symbols[i].offset && pos < ctx->symbols[i].offset + ctx->symbols[i].length) {
            return &ctx->symbols[i];
        }
    }
    return 0;
}
