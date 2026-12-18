#include <stdint.h>

/* paper-only backtest variant: dynamic leverage cap */
uint32_t kraken_dynamic_leverage_cap(uint32_t equity, uint32_t risk_bps) {
    if (risk_bps > 500) risk_bps = 500;
    uint32_t cap = (equity * (10000 - risk_bps)) / 10000;
    if (cap < equity / 10) cap = equity / 10;
    return cap;
}
