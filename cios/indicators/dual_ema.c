#include <stdint.h>
int dual_ema_xover_vol(int fast, int slow, uint64_t vol, uint64_t vol_avg, int paper) {
    if (!paper) return 0;
    if (fast > slow && vol > vol_avg) return 1;
    if (fast < slow && vol > vol_avg) return -1;
    return 0;
}
