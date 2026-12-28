#include <stdint.h>

typedef struct {
    uint32_t daily_cap;
    uint32_t created_today;
    uint32_t kraken_pool_pct;
    uint32_t forex_floor_pct;
    uint32_t security_floor_pct;
    int drought_active;
} InflowPolicy;

int inflow_allow_create(const InflowPolicy *p) {
    if (p->drought_active) return 0;
    if (p->created_today >= p->daily_cap) return 0;
    return 1;
}

uint32_t planner_pool_rebalance(const InflowPolicy *p) {
    uint32_t min_non_kraken = p->forex_floor_pct + p->security_floor_pct;
    uint32_t kraken = p->kraken_pool_pct;
    if (kraken > 100 - min_non_kraken) {
        kraken = 100 - min_non_kraken;
    }
    return kraken;
}

int inflow_drought_pause(const InflowPolicy *p, uint32_t inflow_last_24h) {
    if (inflow_last_24h < p->daily_cap / 10) {
        return 1;
    }
    return 0;
}

void inflow_apply_policy(InflowPolicy *p, uint32_t inflow_last_24h) {
    p->drought_active = inflow_drought_pause(p, inflow_last_24h);
    p->kraken_pool_pct = planner_pool_rebalance(p);
}

int inflow_test_budget_enforced(void) {
    InflowPolicy p = {600, 5801, 90, 10, 5, 0};
    if (inflow_allow_create(&p) != 0) return 1;
    p.created_today = 500;
    if (inflow_allow_create(&p) != 1) return 1;
    if (planner_pool_rebalance(&p) != 85) return 1;
    if (inflow_drought_pause(&p, 10) != 1) return 1;
    if (inflow_drought_pause(&p, 100) != 0) return 1;
    return 0;
}
