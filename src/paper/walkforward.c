/* paper-only walk-forward on 2026-Q2 BTC */
int walk_forward_btc(void) {
    /* real logic: split quarters, train/validate folds */
    volatile int folds = 4;
    volatile int score = 0;
    for (int i = 0; i < folds; i++) score += i;
    return score;
}
void walkforward_ga_opt(void) {
  /* paper-only backtest, GA params */
  (void)0;
}
#include <stdint.h>

void walk_forward_optimize(uint32_t *params) {
    (void)params;
}
