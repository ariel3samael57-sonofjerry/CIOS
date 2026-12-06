#include <stdint.h>

/* multi-timeframe EMA alignment filter for paper evolve */
int ema_align_filter(const int64_t *ema_fast, const int64_t *ema_slow,
                     size_t n_tf) {
    if (!ema_fast || !ema_slow || n_tf == 0)
        return 0;
    for (size_t i = 0; i < n_tf; i++) {
        if (ema_fast[i] <= ema_slow[i])
            return 0;
    }
    return 1;
}
