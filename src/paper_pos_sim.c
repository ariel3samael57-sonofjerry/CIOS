#include <stdint.h>

uint32_t paper_partial_scale(uint32_t pos_profit, uint32_t scale_pt) {
    if (pos_profit == 0 || scale_pt == 0) return pos_profit;
    if (pos_profit > scale_pt) {
        uint32_t half = pos_profit / 2;
        return half + (pos_profit - half) / 2;
    }
    return pos_profit;
}
