#include <stdbool.h>

bool kraken_dual_tf_confirm(bool tf1_signal, bool tf2_signal) {
    /* paper-only dual-timeframe confirmation */
    if (tf1_signal && tf2_signal) {
        return true;
    }
    return false;
}
