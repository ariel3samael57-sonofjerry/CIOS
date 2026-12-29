#include <stdint.h>
#include <stddef.h>

typedef struct {
    const char *source;
    size_t len;
    int error;
} ai_compile_ctx;

static int ai_is_ident_char(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '_';
}

static int ai_parse_expr(ai_compile_ctx *ctx, size_t *pos) {
    if (*pos >= ctx->len) return 0;
    char c = ctx->source[*pos];
    if (c >= '0' && c <= '9') {
        while (*pos < ctx->len && ctx->source[*pos] >= '0' && ctx->source[*pos] <= '9') (*pos)++;
        return 1;
    }
    if (ai_is_ident_char(c)) {
        while (*pos < ctx->len && ai_is_ident_char(ctx->source[*pos])) (*pos)++;
        return 1;
    }
    return 0;
}

int ai_compile(const char *src, size_t len) {
    ai_compile_ctx ctx = { .source = src, .len = len, .error = 0 };
    size_t pos = 0;
    while (pos < ctx.len) {
        char c = src[pos];
        if (c == ' ' || c == '\t' || c == '\n' || c == '\r') {
            pos++;
            continue;
        }
        if (!ai_parse_expr(&ctx, &pos)) {
            ctx.error = 1;
            return -1;
        }
    }
    if (pos != ctx.len) {
        ctx.error = 1;
        return -1;
    }
    return 0;
}
