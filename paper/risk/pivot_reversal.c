// Pivot reversal confirmation logic for paper risk module.
// Returns 1 if a reversal is confirmed, 0 otherwise.
// Parameters:
//   position_side: +1 for long, -1 for short, 0 for flat.
//   pivot_price: price at which pivot was identified.
//   current_price: latest market price.
//   tolerance: optional price tolerance to avoid noise (in same units as price).
//
// A reversal is confirmed when the price moves beyond the pivot in the opposite
// direction of the current position by at least tolerance.
//
// This implementation is deterministic and does not depend on external state.

#include <stdint.h>

int confirm_pivot_reversal(int8_t position_side, int64_t pivot_price,
                           int64_t current_price, int64_t tolerance) {
    if (position_side == 0) {
        return 0;
    }
    if (tolerance < 0) {
        tolerance = -tolerance;
    }
    if (position_side > 0) { // long
        return (current_price <= pivot_price - tolerance) ? 1 : 0;
    } else { // short
        return (current_price >= pivot_price + tolerance) ? 1 : 0;
    }
}

