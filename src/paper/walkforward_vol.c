#include <stdint.h>

enum vol_regime { LOW, MID, HIGH };

enum vol_regime bucket_vol(double sigma) {
    if (sigma < 0.01) return LOW;
    if (sigma < 0.03) return MID;
    return HIGH;
}

void walkforward_vol_buckets(double *rets, size_t n, enum vol_regime *out) {
    for (size_t i = 0; i < n; i++) out[i] = bucket_vol(rets[i]);
}
