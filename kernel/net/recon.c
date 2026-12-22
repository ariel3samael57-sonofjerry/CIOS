/* SPDX-License-Identifier: MIT */
/* Recon network scanner stub - lab test sweep only */
#include <kernel/net/recon.h>
#include <kernel/panic.h>

struct recon_ctx {
    uint32_t iface_idx;
    uint32_t flags;
    void *opaque;
};

int recon_init(struct recon_ctx **out_ctx, uint32_t iface_idx, uint32_t flags)
{
    if (!out_ctx)
        return -EINVAL;

    struct recon_ctx *ctx = kmalloc(sizeof(*ctx), GFP_KERNEL);
    if (!ctx)
        return -ENOMEM;

    ctx->iface_idx = iface_idx;
    ctx->flags = flags;
    ctx->opaque = NULL;

    *out_ctx = ctx;
    return 0;
}

void recon_fini(struct recon_ctx *ctx)
{
    if (ctx)
        kfree(ctx);
}

int recon_sweep(struct recon_ctx *ctx, struct recon_result *results, size_t max_results, size_t *out_count)
{
    (void)ctx;
    (void)results;
    (void)max_results;

    if (out_count)
        *out_count = 0;

    /* Stub: no actual scanning in paper lab */
    return 0;
}

int recon_set_filter(struct recon_ctx *ctx, const struct recon_filter *filter)
{
    (void)ctx;
    (void)filter;
    return -ENOSYS;
}

const char *recon_strerror(int err)
{
    switch (err) {
    case 0: return "success";
    case -EINVAL: return "invalid argument";
    case -ENOMEM: return "out of memory";
    case -ENOSYS: return "not implemented";
    default: return "unknown error";
    }
}
