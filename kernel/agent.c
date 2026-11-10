#include "include/agent.h"
#include "include/policy.h"
#include "include/observe.h"
#include "include/evolve.h"
#include "include/kernel.h"
#include "include/syscall.h"
#include "include/journal.h"
#include "include/learn.h"

static char last_msg[48];
static int last_status;

void agent_init(void) {
    last_msg[0] = 0;
    last_status = 0;
}

static void set_msg(const char *s) {
    int i = 0;
    while (s[i] && i < 47) { last_msg[i] = s[i]; i++; }
    last_msg[i] = 0;
}

const char *agent_last_msg(void) { return last_msg[0] ? last_msg : "(idle)"; }
int agent_last_status(void) { return last_status; }

int agent_tick(void) {
    learn_update();
    int h = learn_hint_agent();
    observe_post(OBS_KIND_EVOLVE, (uint32_t)h, 0, 0);

    /* Policy gate example: if SYS_KILL is denied, agent notes enforcement */
    if (policy_is_enforcing()) {
        /* try a benign path: report */
        set_msg("agent: policy on, observe ok");
        last_status = 1;
        /* Attempt commit only if allowed by "agent policy" — always for now */
        extern int evolve_commit(void);
        /* Don't force commit; just status */
        if (h == 0) set_msg("agent: idle (learn)");
        else if (h == 1) set_msg("agent: observe (learn)");
        else set_msg("agent: aggressive (learn)");
        journal_log(JRN_INFO, "agent tick");
        last_status = 1;
        observe_post(OBS_KIND_PROC, 1, 0, 0);
        return 0;
    }
    set_msg("agent: policy off");
    last_status = 0;
    return -1;
}
