#include <stdbool.h>

bool paper_strategy_adx_filter(double adx, double threshold) {
    if (adx <= 0.0 || threshold <= 0.0) {
        return false;
    }
    return adx >= threshold;
}
