#include <stdint.h>
#include <stddef.h>
#include <string.h>

#define MAX_ORDERS 1024
#define PRICE_BINS 256

typedef struct {
    uint64_t price;
    uint64_t quantity;
    int8_t side;
} order_t;

typedef struct {
    uint64_t bin_price;
    uint64_t total_qty;
    uint32_t count;
} price_bin_t;

typedef struct {
    order_t orders[MAX_ORDERS];
    uint32_t order_count;
    price_bin_t bins[PRICE_BINS];
    uint32_t bin_count;
} clustering_ctx_t;

static void bin_orders(clustering_ctx_t *ctx, uint64_t bin_width) {
    ctx->bin_count = 0;
    memset(ctx->bins, 0, sizeof(ctx->bins));

    for (uint32_t i = 0; i < ctx->order_count; i++) {
        uint64_t bin_idx = (ctx->orders[i].price / bin_width) % PRICE_BINS;
        if (ctx->bins[bin_idx].count == 0) {
            ctx->bins[bin_idx].bin_price = ctx->orders[i].price;
            ctx->bin_count++;
        }
        ctx->bins[bin_idx].total_qty += ctx->orders[i].quantity;
        ctx->bins[bin_idx].count++;
    }
}

uint64_t simulate_cascade(clustering_ctx_t *ctx, uint64_t bin_width, uint64_t impact_factor) {
    bin_orders(ctx, bin_width);

    uint64_t max_cluster_qty = 0;
    uint32_t max_cluster_bin = 0;

    for (uint32_t i = 0; i < PRICE_BINS; i++) {
        if (ctx->bins[i].count > 1 && ctx->bins[i].total_qty > max_cluster_qty) {
            max_cluster_qty = ctx->bins[i].total_qty;
            max_cluster_bin = i;
        }
    }

    if (max_cluster_qty == 0) return 0;

    uint64_t cascade_qty = max_cluster_qty;
    uint64_t current_price = ctx->bins[max_cluster_bin].bin_price;

    for (int32_t i = (int32_t)max_cluster_bin - 1; i >= 0; i--) {
        if (ctx->bins[i].count == 0) continue;
        uint64_t price_gap = current_price - ctx->bins[i].bin_price;
        if (price_gap > bin_width * 4) break;
        uint64_t triggered = (ctx->bins[i].total_qty * impact_factor) / 10000;
        cascade_qty += triggered;
        current_price = ctx->bins[i].bin_price;
    }

    return cascade_qty;
}

uint32_t clustering_risk_score(clustering_ctx_t *ctx, uint64_t bin_width) {
    bin_orders(ctx, bin_width);

    uint64_t total_qty = 0;
    uint32_t clustered_bins = 0;

    for (uint32_t i = 0; i < PRICE_BINS; i++) {
        total_qty += ctx->bins[i].total_qty;
        if (ctx->bins[i].count >= 3) clustered_bins++;
    }

    if (total_qty == 0) return 0;
    return (clustered_bins * 10000) / PRICE_BINS;
}

void clustering_add_order(clustering_ctx_t *ctx, uint64_t price, uint64_t qty, int8_t side) {
    if (ctx->order_count >= MAX_ORDERS) return;
    ctx->orders[ctx->order_count++] = (order_t){price, qty, side};
}

void clustering_reset(clustering_ctx_t *ctx) {
    ctx->order_count = 0;
    ctx->bin_count = 0;
    memset(ctx->bins, 0, sizeof(ctx->bins));
}

#ifdef CLUSTERING_TEST
#include <assert.h>
#include <stdio.h>

int main(void) {
    clustering_ctx_t ctx = {0};
    clustering_reset(&ctx);

    clustering_add_order(&ctx, 10000, 100, -1);
    clustering_add_order(&ctx, 10001, 200, -1);
    clustering_add_order(&ctx, 10002, 150, -1);
    clustering_add_order(&ctx, 10050, 50, -1);
    clustering_add_order(&ctx, 10100, 300, -1);

    uint64_t cascade = simulate_cascade(&ctx, 10, 5000);
    assert(cascade > 450);

    uint32_t score = clustering_risk_score(&ctx, 10);
    assert(score > 100);

    clustering_reset(&ctx);
    clustering_add_order(&ctx, 10000, 100, -1);
    clustering_add_order(&ctx, 20000, 100, -1);
    cascade = simulate_cascade(&ctx, 10, 5000);
    assert(cascade == 0);

    printf("All tests passed\n");
    return 0;
}
#endif
