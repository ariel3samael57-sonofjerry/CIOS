#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t token_budget;
    uint32_t token_used;
    bool self_heal_enabled;
    bool balancer_active;
} SysState;

bool sys_improve_init(SysState *s) {
    if (!s) return false;
    s->token_budget = 1000;
    s->token_used = 0;
    s->self_heal_enabled = true;
    s->balancer_active = true;
    return true;
}

bool sys_improve_check_waste(const SysState *s) {
    if (!s) return false;
    if (s->token_used > s->token_budget) return true;
    return false;
}

void sys_improve_heal(SysState *s) {
    if (!s || !s->self_heal_enabled) return;
    if (s->token_used > s->token_budget) {
        s->token_used = 0;
    }
}

uint32_t sys_improve_balance(SysState *s) {
    if (!s || !s->balancer_active) return 0;
    if (s->token_used > s->token_budget) {
        return s->token_budget - s->token_used;
    }
    return s->token_budget - s->token_used;
}

bool sys_improve_verify(const SysState *s) {
    if (!s) return false;
    if (s->token_used > s->token_budget) return false;
    if (!s->self_heal_enabled) return false;
    if (!s->balancer_active) return false;
    return true;
}
