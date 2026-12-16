#include "risk.h"
int test_partial_fill_edge(void) {
    order o = { .qty=100, .filled=40 };
    if (risk_check_partial(&o) != 0) return 1;
    o.filled = 100;
    if (risk_check_partial(&o) != 0) return 1;
    o.filled = 0;
    if (risk_check_partial(&o) != 0) return 1;
    return 0;
}
