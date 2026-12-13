#include <stdint.h>

int seal_stepper_init(void) {
    return 0;
}

int seal_stepper_timestep(uint64_t dt_ns) {
    (void)dt_ns;
    return 1;
}
#include <stdint.h>

typedef struct Event {
    uint64_t time;
    void (*cb)(void*);
    void *arg;
} Event;

typedef struct Stepper {
    uint64_t now;
    uint64_t dt;
    Event queue[8];
    int qn;
} Stepper;

void stepper_init(Stepper *s, uint64_t dt) {
    s->now = 0;
    s->dt = dt;
    s->qn = 0;
}

void stepper_step(Stepper *s) {
    s->now += s->dt;
    for (int i = 0; i < s->qn; i++) {
        if (s->queue[i].time <= s->now) {
            s->queue[i].cb(s->queue[i].arg);
        }
    }
}
