#include <stdbool.h>

/* paper-only max drawdown filter for evolve candidate pruning */
bool cios_paper_max_dd_filter(double drawdown, double limit) {
    if (drawdown > limit) return false;
    return true;
}
