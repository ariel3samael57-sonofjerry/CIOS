#include "cios.h"

int mc_seed_variance_report(void) {
    /* paper-only Monte-Carlo seed variance for existing strategies */
    uint64_t seeds[4] = {0x1234, 0x5678, 0x9abc, 0xdef0};
    for (int i = 0; i < 4; i++) run_paper_strategy(seeds[i]);
    return 0;
}
