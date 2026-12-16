#include <stdint.h>

int session_volume_filter(uint64_t vol, uint64_t thresh) {
    if (thresh == 0) return 1;
    return vol >= thresh;
}

int backtest_paper_session(uint64_t *vols, size_t n, uint64_t thresh) {
    for (size_t i = 0; i < n; i++) {
        if (!session_volume_filter(vols[i], thresh)) return 0;
    }
    return 1;
}
