#include "cios.h"

int run_walkforward_paper(void) {
    strategy_set_t *s = load_paper_strategies();
    if (!s) return -1;
    walkforward_result_t r = walk_forward(s, PAPER_ONLY);
    return validate_paper(r) ? 0 : -2;
}
