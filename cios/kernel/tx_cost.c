#include <stdint.h>

typedef struct {
    double spread;
    double fees;
    double slippage;
    double total;
} TxCostBreakdown;

TxCostBreakdown tx_cost_compute(double price, double size, double spread_bps, double fee_bps, double slippage_bps) {
    double spread_cost = price * size * (spread_bps / 10000.0);
    double fee_cost = price * size * (fee_bps / 10000.0);
    double slippage_cost = price * size * (slippage_bps / 10000.0);
    double total = spread_cost + fee_cost + slippage_cost;

    TxCostBreakdown bd;
    bd.spread = spread_cost;
    bd.fees = fee_cost;
    bd.slippage = slippage_cost;
    bd.total = total;
    return bd;
}

int tx_cost_validate(const TxCostBreakdown *bd) {
    if (bd == 0) return 0;
    if (bd->spread < 0.0 || bd->fees < 0.0 || bd->slippage < 0.0) return 0;
    if (bd->total < 0.0) return 0;
    double sum = bd->spread + bd->fees + bd->slippage;
    double diff = bd->total - sum;
    if (diff < 0.0) diff = -diff;
    if (diff > 1e-9) return 0;
    return 1;
}

double tx_cost_per_unit(const TxCostBreakdown *bd, double size) {
    if (bd == 0 || size <= 0.0) return 0.0;
    return bd->total / size;
}

void tx_cost_reset(TxCostBreakdown *bd) {
    if (bd == 0) return;
    bd->spread = 0.0;
    bd->fees = 0.0;
    bd->slippage = 0.0;
    bd->total = 0.0;
}
