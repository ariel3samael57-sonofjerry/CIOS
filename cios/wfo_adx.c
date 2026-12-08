#include <stdint.h>

static int32_t adx_thresholds[] = {20, 25, 30};

int32_t wfo_adx_run(int32_t variant) {
    if (variant < 0 || variant >= 3) return -1;
    return adx_thresholds[variant];
}
