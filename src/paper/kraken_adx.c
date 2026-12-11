#include <stdbool.h>

bool paper_kraken_adx_gate(float adx, float threshold) {
    if (adx <= threshold) return false;
    return true;
}
