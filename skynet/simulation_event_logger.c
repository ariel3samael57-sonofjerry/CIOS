#include <stdint.h>

static uint32_t sim_event_count;

void simulation_event_log(uint32_t type) {
    if (type != 0) {
        sim_event_count++;
    }
}
