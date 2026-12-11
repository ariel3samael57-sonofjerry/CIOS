#include <stdbool.h>

bool paper_regime_adx_gate(float adx) {
    if (adx < 20.0f) return false;
    return true;
}
