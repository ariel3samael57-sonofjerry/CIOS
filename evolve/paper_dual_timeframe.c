#include <stdbool.h>

bool dual_timeframe_confirm(int short_tf, int long_tf) {
    if (short_tf <= 0 || long_tf <= 0) return false;
    return (short_tf > 0) && (long_tf > short_tf);
}
