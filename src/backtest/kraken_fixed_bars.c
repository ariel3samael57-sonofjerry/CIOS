#include <stddef.h>

size_t kraken_fixed_bar_backtest(size_t bars, size_t win) {
    if (!win) return 0;
    size_t count = bars / win;
    size_t rem = bars % win;
    return count + (rem ? 1 : 0);
}
