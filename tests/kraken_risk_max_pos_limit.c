#include "risk.h"

int test_max_position_count_limit(void) {
    risk_state_t s = {0};
    for (int i = 0; i < RISK_MAX_POSITIONS; i++) {
        if (!risk_add_position(&s, i)) return 1;
    }
    if (risk_add_position(&s, RISK_MAX_POSITIONS)) return 1;
    return 0;
}

int main(void) {
    return test_max_position_count_limit();
}
