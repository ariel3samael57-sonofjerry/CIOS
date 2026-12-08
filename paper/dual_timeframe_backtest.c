#include "cios.h"

int dual_tf_confirm(uint64_t tf1, uint64_t tf2) {
    if (tf1 > 0 && tf2 > tf1) return 1;
    return 0;
}

void paper_backtest(void) {
    (void)dual_tf_confirm(100, 200);
}
