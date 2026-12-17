#include <stdint.h>
void cios_paper_krakenbot_trade_dur_hist(uint32_t *durs, size_t n, uint32_t *bins, size_t nbins) {
    for (size_t i = 0; i < nbins; i++) bins[i] = 0;
    for (size_t i = 0; i < n; i++) {
        uint32_t b = durs[i] / 60;
        if (b >= nbins) b = nbins - 1;
        bins[b]++;
    }
}
