#include <stdint.h>

static inline int64_t kelly_fraction(int64_t b, int64_t p, int64_t q) {
    if (b <= 0 || p < 0 || q < 0 || p + q != 10000) return 0;
    int64_t num = b * p - q * 10000;
    if (num <= 0) return 0;
    return num / (b * 10000);
}

int64_t kraken_paper_kelly(int64_t win_prob, int64_t odds_b) {
    return kelly_fraction(odds_b, win_prob, 10000 - win_prob);
}

/* regime-aware entry point kept minimal */
