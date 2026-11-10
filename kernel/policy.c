#include "include/policy.h"
#include "include/observe.h"
#include "include/kernel.h"
#include "include/syscall.h"

#define POLICY_MAX 64
static uint8_t deny[POLICY_MAX];
static int enforcing = 1;

void policy_init(void) {
    for (int i = 0; i < POLICY_MAX; i++) deny[i] = 0;
    enforcing = 1;
    /* Example soft policy: none denied by default — demo can deny SYS_KILL */
}

void policy_set_enforce(int on) { enforcing = on ? 1 : 0; }
int policy_is_enforcing(void) { return enforcing; }

void policy_deny(uint64_t syscall_num) {
    if (syscall_num < POLICY_MAX)
        deny[syscall_num] = 1;
}

void policy_allow(uint64_t syscall_num) {
    if (syscall_num < POLICY_MAX)
        deny[syscall_num] = 0;
}

int policy_check(uint64_t syscall_num) {
    if (!enforcing) return 0;
    if (syscall_num < POLICY_MAX && deny[syscall_num]) {
        observe_post(OBS_KIND_POLICY, (uint32_t)syscall_num, 0, 0);
        return -1;
    }
    return 0;
}

void policy_report(void) {
    console_write("policy: enforce=");
    console_write(enforcing ? "on" : "off");
    console_write(" denied=[");
    int any = 0;
    for (int i = 0; i < POLICY_MAX; i++) {
        if (deny[i]) {
            if (any) console_write(",");
            console_write_dec((uint64_t)i);
            any = 1;
        }
    }
    if (!any) console_write("none");
    console_write("]\n");
    console_write("  cmds: policy | policy deny <n> | policy allow <n>\n");
    console_write("        policy on | policy off\n");
}
