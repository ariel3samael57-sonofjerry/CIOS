#include <stdint.h>
#include <stddef.h>

typedef struct {
    char symbol[8];
    double target_weight;
    double current_value;
} Asset;

typedef struct {
    Asset assets[16];
    size_t count;
    double total_value;
} Portfolio;

typedef struct {
    char symbol[8];
    double amount;
    int is_buy;
} Order;

typedef struct {
    Order orders[16];
    size_t count;
} RebalancePlan;

static void portfolio_update_total(Portfolio *p) {
    p->total_value = 0.0;
    for (size_t i = 0; i < p->count; i++) {
        p->total_value += p->assets[i].current_value;
    }
}

static void portfolio_rebalance(Portfolio *p, RebalancePlan *plan) {
    plan->count = 0;
    if (p->total_value <= 0.0) return;

    for (size_t i = 0; i < p->count; i++) {
        Asset *a = &p->assets[i];
        double target_value = p->total_value * a->target_weight;
        double diff = target_value - a->current_value;

        if (diff > 1e-9) {
            plan->orders[plan->count].symbol[0] = a->symbol[0];
            plan->orders[plan->count].symbol[1] = a->symbol[1];
            plan->orders[plan->count].symbol[2] = a->symbol[2];
            plan->orders[plan->count].symbol[3] = a->symbol[3];
            plan->orders[plan->count].symbol[4] = a->symbol[4];
            plan->orders[plan->count].symbol[5] = a->symbol[5];
            plan->orders[plan->count].symbol[6] = a->symbol[6];
            plan->orders[plan->count].symbol[7] = a->symbol[7];
            plan->orders[plan->count].amount = diff;
            plan->orders[plan->count].is_buy = 1;
            plan->count++;
        } else if (diff < -1e-9) {
            plan->orders[plan->count].symbol[0] = a->symbol[0];
            plan->orders[plan->count].symbol[1] = a->symbol[1];
            plan->orders[plan->count].symbol[2] = a->symbol[2];
            plan->orders[plan->count].symbol[3] = a->symbol[3];
            plan->orders[plan->count].symbol[4] = a->symbol[4];
            plan->orders[plan->count].symbol[5] = a->symbol[5];
            plan->orders[plan->count].symbol[6] = a->symbol[6];
            plan->orders[plan->count].symbol[7] = a->symbol[7];
            plan->orders[plan->count].amount = -diff;
            plan->orders[plan->count].is_buy = 0;
            plan->count++;
        }
    }
}
