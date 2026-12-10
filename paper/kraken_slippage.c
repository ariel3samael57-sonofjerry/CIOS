#include <stdint.h>

double kraken_paper_slippage(uint64_t size, uint64_t liq) {
    if (size > liq / 10) return (double)size * 0.005;
    if (size > liq / 20) return (double)size * 0.002;
    return 0.0;
}
