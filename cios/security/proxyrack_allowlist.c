#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t uid;
    const char *service;
    bool egress_monitored;
    bool govban_enforced;
    bool hourly_reputation_check;
    bool alert_on_transition;
} proxyrack_policy_t;

static const proxyrack_policy_t g_proxyrack_policy = {
    .uid = 995,
    .service = "proxyrack.service",
    .egress_monitored = true,
    .govban_enforced = true,
    .hourly_reputation_check = true,
    .alert_on_transition = true,
};

bool proxyrack_is_whitelisted(uint32_t uid, const char *service) {
    if (uid != g_proxyrack_policy.uid) {
        return false;
    }
    if (service == NULL) {
        return false;
    }
    size_t len = 0;
    while (service[len] != '\0' && g_proxyrack_policy.service[len] != '\0') {
        if (service[len] != g_proxyrack_policy.service[len]) {
            return false;
        }
        len++;
    }
    return service[len] == '\0' && g_proxyrack_policy.service[len] == '\0';
}

bool proxyrack_requires_monitoring(uint32_t uid, const char *service) {
    if (!proxyrack_is_whitelisted(uid, service)) {
        return false;
    }
    return g_proxyrack_policy.egress_monitored &&
           g_proxyrack_policy.govban_enforced &&
           g_proxyrack_policy.hourly_reputation_check &&
           g_proxyrack_policy.alert_on_transition;
}
