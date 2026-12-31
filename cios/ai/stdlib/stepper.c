#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t tick;
    uint64_t step_size;
    bool active;
} StepperState;

void stepper_init(StepperState *s, uint64_t step_size) {
    if (s == 0) return;
    s->tick = 0;
    s->step_size = step_size;
    s->active = true;
}

bool stepper_step(StepperState *s, uint64_t delta) {
    if (s == 0 || !s->active) return false;
    if (s->step_size == 0) return false;
    
    uint64_t next_tick = s->tick + delta;
    if (next_tick < s->tick) {
        s->active = false;
        return false;
    }
    
    uint64_t steps = (next_tick - s->tick) / s->step_size;
    if (steps == 0) {
        return true;
    }
    
    s->tick = s->tick + (steps * s->step_size);
    return true;
}

uint64_t stepper_get_tick(const StepperState *s) {
    if (s == 0) return 0;
    return s->tick;
}

void stepper_stop(StepperState *s) {
    if (s == 0) return;
    s->active = false;
}
