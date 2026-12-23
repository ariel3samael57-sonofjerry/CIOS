#ifndef CIOS_STATIC_ANALYSIS_H
#define CIOS_STATIC_ANALYSIS_H

#include <stddef.h>
#include <stdint.h>

/* Static analysis stubs for language frontends.
 * These are no-op implementations; real analyzers override via weak symbols
 * or link-time substitution. */

enum cios_lang_kind {
    CIOS_LANG_C,
    CIOS_LANG_ASM,
    CIOS_LANG_RUST,
    CIOS_LANG_SEAL,
    CIOS_LANG_COUNT
};

struct cios_analysis_ctx {
    enum cios_lang_kind lang;
    const char *source_path;
    void *opaque;
};

/* Called once per translation unit before analysis. */
static inline void cios_analysis_begin(struct cios_analysis_ctx *ctx)
{
    (void)ctx;
}

/* Called for each function/declaration visited. */
static inline void cios_analysis_visit_fn(struct cios_analysis_ctx *ctx,
                                          const char *fn_name,
                                          uintptr_t addr)
{
    (void)ctx; (void)fn_name; (void)addr;
}

/* Called after analysis completes. */
static inline void cios_analysis_end(struct cios_analysis_ctx *ctx)
{
    (void)ctx;
}

#endif /* CIOS_STATIC_ANALYSIS_H */
