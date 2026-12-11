#include "risk.h"

void paper_partial_profit_ladder(paper_position *pos, double *levels, size_t n) {
    if (!pos || !levels || n == 0) return;
    double entry = pos->entry_price;
    double size = pos->size;
    for (size_t i = 0; i < n; ++i) {
        double tp = entry + (levels[i] * (pos->is_long ? 1.0 : -1.0));
        double partial = size / (n + 1);
        pos->realized_pnl += partial * (tp - entry);
        pos->size -= partial;
    }
}
