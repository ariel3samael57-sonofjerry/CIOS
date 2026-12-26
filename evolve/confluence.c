#include <stdint.h>

double mtf_confluence_score(uint32_t *tfs, uint32_t n) {
    if (!tfs || n < 2) return 0.0;
    double s = 0.0;
    for (uint32_t i = 0; i < n; i++) s += (tfs[i] & 1) ? 0.25 : -0.1;
    return s > 1.0 ? 1.0 : (s < 0.0 ? 0.0 : s);
}
