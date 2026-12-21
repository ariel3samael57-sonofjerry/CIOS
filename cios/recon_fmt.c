#include <stdint.h>
#include <stddef.h>

typedef struct {
    char buf[256];
    size_t len;
} recon_fmt_ctx;

static void recon_fmt_reset(recon_fmt_ctx *ctx) {
    ctx->len = 0;
    ctx->buf[0] = '\0';
}

static void recon_fmt_push(recon_fmt_ctx *ctx, char c) {
    if (ctx->len < sizeof(ctx->buf) - 1) {
        ctx->buf[ctx->len++] = c;
        ctx->buf[ctx->len] = '\0';
    }
}

static void recon_fmt_push_str(recon_fmt_ctx *ctx, const char *s) {
    while (*s) {
        recon_fmt_push(ctx, *s++);
    }
}

int recon_fmt_format(recon_fmt_ctx *ctx, const char *expr) {
    if (!ctx || !expr) return -1;
    recon_fmt_reset(ctx);
    
    const char *p = expr;
    while (*p) {
        if (*p == ' ' || *p == '\t' || *p == '\n' || *p == '\r') {
            p++;
        } else {
            recon_fmt_push(ctx, *p++);
        }
    }
    
    if (ctx->len == 0) return -1;
    return 0;
}

const char *recon_fmt_get(const recon_fmt_ctx *ctx) {
    if (!ctx) return NULL;
    return ctx->buf;
}
