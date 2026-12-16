#include <stdbool.h>

bool dual_timeframe_confirm(int short_sig, int long_sig) {
    if (short_sig == 0 || long_sig == 0) return false;
    return short_sig == long_sig;
}
