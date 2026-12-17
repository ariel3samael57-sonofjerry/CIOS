#include <stdint.h>

static uint64_t simulate_latency(uint64_t load) {
    return load * 2 + 1;
}

int main(void) {
    uint64_t loads[3] = {10, 100, 1000};
    for (int i = 0; i < 3; i++) {
        uint64_t lat = simulate_latency(loads[i]);
        if (lat < loads[i]) return 1;
    }
    return 0;
}
