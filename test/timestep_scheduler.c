#include <stdint.h>
int timestep_sched_test(void) {
    uint64_t t = 0;
    for (int i = 0; i < 4; i++) {
        t += 100;
        if (t != (uint64_t)(i+1)*100) return 1;
    }
    return 0;
}
