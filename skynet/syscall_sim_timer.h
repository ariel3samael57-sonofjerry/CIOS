#ifndef SKYNET_SYSCALL_SIM_TIMER_H
#define SKYNET_SYSCALL_SIM_TIMER_H

#include <stdint.h>

#define SYS_SIM_TIMER_CREATE   0x400
#define SYS_SIM_TIMER_SET      0x401
#define SYS_SIM_TIMER_GET      0x402
#define SYS_SIM_TIMER_CANCEL   0x403

struct sim_timer_spec {
    uint64_t deadline_ns;
    uint64_t period_ns;
    int      clock_id;
    void (*callback)(void *);
    void *arg;
};

int sys_sim_timer_create(const struct sim_timer_spec *spec, int *out_timer_id);
int sys_sim_timer_set(int timer_id, const struct sim_timer_spec *spec);
int sys_sim_timer_get(int timer_id, struct sim_timer_spec *spec);
int sys_sim_timer_cancel(int timer_id);

#endif

