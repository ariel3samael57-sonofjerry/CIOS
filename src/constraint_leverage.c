#include <stdbool.h>

bool cios_validate_leverage_cap(long leverage, long cap) {
    if (cap <= 0) return false;
    if (leverage < 0) return false;
    return leverage <= cap;
}
