#include <stdbool.h>

/* Paper Kraken volume spike filter for entry signals (testnet only) */
bool kraken_vol_spike_filter(double vol, double avg_vol) {
    if (avg_vol <= 0.0) return false;
    return vol > (2.0 * avg_vol);
}
