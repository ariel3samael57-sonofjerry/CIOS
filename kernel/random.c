#include <stdint.h>
#include <stddef.h>

static uint64_t rdrand() {
    uint64_t value;
    __asm__ volatile ("rdrand %0" : "=r" (value));
    return value;
}

static void add_jitter(uint64_t *entropy) {
    static uint64_t last_time = 0;
    uint64_t current_time = get_current_time(); // Assume this function exists
    if (last_time != 0) {
        *entropy ^= current_time - last_time;
    }
    last_time = current_time;
}

void fill_entropy_buffer(void *buffer, size_t length) {
    uint64_t *entropy_buffer = (uint64_t *)buffer;
    for (size_t i = 0; i < length / sizeof(uint64_t); i++) {
        entropy_buffer[i] = rdrand();
        add_jitter(&entropy_buffer[i]);
    }
}
