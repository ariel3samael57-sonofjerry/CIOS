#include <stdbool.h>

/* paper-only ADX slope variant for regime filter */
bool adx_slope_paper(float adx, float slope) {
    return (adx > 20.0f) && (slope > 0.0f);
}
