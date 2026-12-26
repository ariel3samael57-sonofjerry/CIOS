#include "regime.h"

int rsi_divergence_filter(struct regime *r) {
    if (r->rsi > 70 && r->price < r->prev_price) return 1;
    if (r->rsi < 30 && r->price > r->prev_price) return 1;
    return 0;
}
