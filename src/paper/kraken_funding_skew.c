#include <stdbool.h>

bool kraken_funding_skew_continuation(float prev, float curr) {
    if (prev == 0.0f) return false;
    return (curr > 0.0f && prev > 0.0f) || (curr < 0.0f && prev < 0.0f);
}
