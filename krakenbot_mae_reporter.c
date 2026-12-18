#include <stdint.h>

/* paper-only MAE reporter for krakenbot */
int32_t krakenbot_mae_report(int32_t entry, int32_t low, int32_t high) {
    if (entry <= 0) return 0;
    int32_t adverse = (low < entry) ? (entry - low) : 0;
    int32_t favorable = (high > entry) ? (high - entry) : 0;
    if (adverse > favorable) return adverse;
    return 0; /* paper sim only */
}
