#include "points_ledger.h"

int points_credit(uint64_t task_id, const uint8_t *result_hash, const uint8_t *verify_rec, const uint8_t *onchain_tx, uint64_t gpu_id, uint64_t provider_id, uint64_t points) {
    if (!onchain_tx) return -1;
    if (exceeds_cap(gpu_id, provider_id, points)) return -2;
    append_ledger(task_id, result_hash, verify_rec, onchain_tx, points);
    return 0;
}

void epoch_snapshot(void) {
    hash_chain_publish();
}
