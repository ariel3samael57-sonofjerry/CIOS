#include "risk.h"
#include "test.h"

static int test_max_drawdown_breaker(void) {
    series_t s = sim_series(100, 0.02);
    risk_params_t p = {.max_dd = 0.15};
    int tripped = risk_check_drawdown(&s, &p);
    ASSERT_EQ(tripped, 1);
    return 0;
}

TEST(risk_max_drawdown, test_max_drawdown_breaker);
