#include "../krakenbot.h"

static int test_session_drawdown(void) {
    drawdown_state_t s = {0};
    s.balance = 10000;
    if (update_drawdown(&s, 9500) != 500) return 1;
    if (update_drawdown(&s, 10200) != 0) return 1;
    return 0;
}

int main(void) {
    if (test_session_drawdown()) return 1;
    return 0;
}
