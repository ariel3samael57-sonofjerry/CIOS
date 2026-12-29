#include "cios.h"

uint64_t cios_paper_vol_scale(uint64_t base_bet, uint64_t atr) {
    if (!cios_is_paper()) return 0;
    if (atr == 0) return base_bet;
    return base_bet / atr;
}
