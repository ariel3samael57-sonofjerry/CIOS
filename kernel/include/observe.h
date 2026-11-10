#pragma once
#include <stdint.h>

#define OBS_RING 32
#define OBS_KIND_SYSCALL 1
#define OBS_KIND_PROC    2
#define OBS_KIND_EVOLVE  3
#define OBS_KIND_POLICY  4

struct obs_event {
    uint32_t kind;
    uint32_t code;   /* syscall num or status */
    uint32_t a0;
    uint32_t pid;
    uint64_t ticks;
};

void observe_init(void);
void observe_post(uint32_t kind, uint32_t code, uint32_t a0, uint32_t pid);
int  observe_get(int index, struct obs_event *out); /* index 0 = newest */
int  observe_count(void);
void observe_report(void);
