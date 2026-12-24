#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t start_ns;
    uint64_t end_ns;
    uint64_t duration_ns;
    bool valid;
} BootTimingRecord;

static uint64_t rdtsc_ns(void) {
    uint32_t lo, hi;
    __asm__ volatile ("rdtsc" : "=a"(lo), "=d"(hi));
    return ((uint64_t)hi << 32) | lo;
}

void boot_timing_start(BootTimingRecord *rec) {
    rec->start_ns = rdtsc_ns();
    rec->end_ns = 0;
    rec->duration_ns = 0;
    rec->valid = true;
}

void boot_timing_stop(BootTimingRecord *rec) {
    if (!rec->valid) return;
    rec->end_ns = rdtsc_ns();
    if (rec->end_ns >= rec->start_ns) {
        rec->duration_ns = rec->end_ns - rec->start_ns;
    } else {
        rec->duration_ns = 0;
    }
    rec->valid = false;
}

uint64_t boot_timing_get_duration(const BootTimingRecord *rec) {
    if (!rec || !rec->valid) return 0;
    return rec->duration_ns;
}

bool boot_timing_is_valid(const BootTimingRecord *rec) {
    return rec && rec->valid;
}

void boot_timing_reset(BootTimingRecord *rec) {
    if (rec) {
        rec->start_ns = 0;
        rec->end_ns = 0;
        rec->duration_ns = 0;
        rec->valid = false;
    }
}
