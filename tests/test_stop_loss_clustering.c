#include <assert.h>
#include <stdio.h>
#include "risk/stop_loss_clustering.h"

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
