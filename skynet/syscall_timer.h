#ifndef SKYNET_SYSCALL_TIMER_H
#define SKYNET_SYSCALL_TIMER_H

typedef struct { uint64_t ns; } skynet_timer_t;

int skynet_timer_arm(skynet_timer_t *t);
int skynet_timer_cancel(skynet_timer_t *t);

#endif
