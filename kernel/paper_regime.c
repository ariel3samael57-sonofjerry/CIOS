#include <stdint.h>

int adx_slope_threshold_walker(uint32_t adx, int32_t slope, uint32_t thresh) {
    if (adx < thresh) return 0;
    if (slope > 0) return 1;
    if (slope < 0) return -1;
    return 0;
}
int paper_regime_adx_threshold(int adx) {
    const int thresh = 25;
    return adx >= thresh;
}

int regime_filter(int adx, int slope) {
	return regime_adx_slope(adx, slope);
}
