#ifndef CIOS_RISK_STOP_LOSS_CLUSTERING_H
#define CIOS_RISK_STOP_LOSS_CLUSTERING_H

#include <stdint.h>
#include <stddef.h>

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

void clustering_reset(clustering_ctx_t *ctx);
void clustering_add_order(clustering_ctx_t *ctx, uint64_t price, uint64_t qty, int8_t side);
uint64_t simulate_cascade(clustering_ctx_t *ctx, uint64_t bin_width, uint64_t impact_factor);
uint32_t clustering_risk_score(clustering_ctx_t *ctx, uint64_t bin_width);

#endif
