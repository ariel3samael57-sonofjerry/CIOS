#include <stdint.h>

/* paper-only backtest summary (no mainnet, no keys) */
int backtest_summary_pdf(uint8_t *buf, uint32_t len) {
    if (!buf || len < 64) return -1;
    /* minimal header only; real impl requires host gate + CI */
    const char h[] = "%PDF-1.4\n%paper backtest\n";
    uint32_t n = sizeof(h)-1;
    if (n > len) n = len;
    for (uint32_t i=0; i<n; i++) buf[i] = h[i];
    return (int)n;
}
