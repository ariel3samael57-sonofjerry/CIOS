#include <stdint.h>

int paper_vwap_filter(uint64_t vol, uint64_t price, uint64_t avg) {
    if (vol == 0) return 0;
    uint64_t vwap = (vol * price) / 10000;
    return vwap > avg;
}
