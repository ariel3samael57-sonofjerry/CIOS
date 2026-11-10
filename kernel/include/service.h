#pragma once
#include <stdint.h>

#define SVC_MAX 8
#define SVC_NAME 16

enum svc_state {
    SVC_STOPPED = 0,
    SVC_RUNNING = 1,
    SVC_FAILED  = 2
};

struct service {
    char name[SVC_NAME];
    int  used;
    int  state;
    int  restarts;
    uint64_t started_ticks;
};

void service_init(void);
int  service_register(const char *name);
int  service_start(const char *name);
int  service_stop(const char *name);
int  service_status(const char *name); /* state or -1 */
void service_report(void);
/* Built-in boot services */
void service_boot_defaults(void);
int  service_load_units(void);
int  service_apply_units(void);

