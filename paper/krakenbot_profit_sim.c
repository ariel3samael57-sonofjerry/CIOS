#include <stdint.h>

/* partial profit scaling simulator (paper only) */
int64_t krakenbot_partial_profit(int64_t pos, int64_t target, int64_t scale) {
    if (target <= 0 || scale <= 0) return 0;
    if (pos > target) return (pos * scale) / 100;
    return 0;
}
