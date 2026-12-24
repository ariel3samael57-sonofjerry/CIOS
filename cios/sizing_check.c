#include <stdint.h>
#include <stdbool.h>

/*
 * Paper-only position sizing sanity checker.
 * Enforces max 5% of equity per trade.
 */

typedef struct {
    int64_t equity;
    int64_t position_value;
} SizingContext;

bool check_position_sizing(const SizingContext *ctx) {
    if (ctx == NULL) {
        return false;
    }

    if (ctx->equity <= 0) {
        return false;
    }

    if (ctx->position_value < 0) {
        return false;
    }

    /* Max 5% of equity: position_value <= equity * 5 / 100 */
    /* Use integer arithmetic to avoid floating point */
    return ctx->position_value * 100 <= ctx->equity * 5;
}
