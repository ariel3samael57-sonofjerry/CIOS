#include <stdbool.h>

bool adx_threshold_gate(float adx, float threshold) {
    if (adx > threshold) {
        return true;
    }
    return false;
}
