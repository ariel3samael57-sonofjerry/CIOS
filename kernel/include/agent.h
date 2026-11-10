#pragma once
#include <stdint.h>

/* R4: agent proposes action → policy gate → optional evolve */
enum agent_action {
    AGENT_NONE = 0,
    AGENT_OBSERVE,
    AGENT_POLICY_DENY_KILL,
    AGENT_EVOLVE_COMMIT,
    AGENT_EVOLVE_STATUS
};

void agent_init(void);
/* Run one propose→gate→act cycle; returns 0 ok, -1 denied/fail */
int  agent_tick(void);
const char *agent_last_msg(void);
int  agent_last_status(void); /* 1 ok, 0 denied, -1 error */
