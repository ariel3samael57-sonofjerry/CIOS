#include <stdint.h>

/* paper only: ATR percent position sizing, no keys, no live */
uint64_t paper_kraken_atr_size(uint64_t capital, uint64_t atr,
                               uint64_t risk_pct) {
    if (atr == 0 || risk_pct == 0 || capital == 0)
        return 0;
    uint64_t risk_amt = (capital * risk_pct) / 100;
    return risk_amt / atr;
}
