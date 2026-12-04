/* fitness ablation: tx cost penalty */
#include <stdint.h>
static int64_t fitness_ablate_tx(int64_t base, int64_t tx_cost, int enable) {
    return enable ? base - tx_cost : base;
}
