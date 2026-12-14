#include <stdint.h>

typedef struct {
    uint64_t entry_ts;
    uint64_t exit_ts;
} paper_trade;

static uint64_t trade_duration(const paper_trade *t) {
    return t->exit_ts - t->entry_ts;
}

static uint64_t holding_period(const paper_trade *t) {
    return trade_duration(t) / 86400ULL;
}
