#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double entry_price;
    double current_price;
    double initial_stop;
    double target1;
    double target2;
    double target3;
    double position_size;
} PaperPosition;

typedef struct {
    double remaining_size;
    double realized_pnl;
    bool closed;
} ScalingResult;

ScalingResult apply_partial_profit_scaling(const PaperPosition *pos) {
    ScalingResult res = {
        .remaining_size = pos->position_size,
        .realized_pnl = 0.0,
        .closed = false
    };

    if (pos->current_price >= pos->target3) {
        res.remaining_size = 0.0;
        res.realized_pnl = (pos->current_price - pos->entry_price) * pos->position_size;
        res.closed = true;
    } else if (pos->current_price >= pos->target2) {
        double close_size = pos->position_size * 0.5;
        res.remaining_size = pos->position_size - close_size;
        res.realized_pnl = (pos->current_price - pos->entry_price) * close_size;
    } else if (pos->current_price >= pos->target1) {
        double close_size = pos->position_size * 0.3;
        res.remaining_size = pos->position_size - close_size;
        res.realized_pnl = (pos->current_price - pos->entry_price) * close_size;
    } else if (pos->current_price <= pos->initial_stop) {
        res.remaining_size = 0.0;
        res.realized_pnl = (pos->current_price - pos->entry_price) * pos->position_size;
        res.closed = true;
    }

    return res;
}
