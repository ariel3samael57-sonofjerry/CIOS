#include <stdint.h>

typedef struct {
    uint64_t monotonic_ns;
    uint64_t wall_ns;
    uint64_t drift_ns;
    int verified;
} cios_time_state_t;

static cios_time_state_t g_time_state = {0, 0, 0, 0};

static uint64_t cios_rdtsc(void) {
    uint32_t lo, hi;
    __asm__ volatile ("rdtsc" : "=a"(lo), "=d"(hi));
    return ((uint64_t)hi << 32) | lo;
}

static uint64_t cios_clock_gettime_ns(void) {
    uint64_t sec, nsec;
    __asm__ volatile (
        "syscall"
        : "=a"(sec), "=r"(nsec)
        : "a"(31), "D"(0), "S"(0), "D"(0)
        : "rcx", "r11", "memory"
    );
    return sec * 1000000000ULL + nsec;
}

void cios_time_init(void) {
    g_time_state.monotonic_ns = cios_rdtsc();
    g_time_state.wall_ns = cios_clock_gettime_ns();
    g_time_state.drift_ns = 0;
    g_time_state.verified = 1;
}

void cios_time_verify(void) {
    uint64_t m_now = cios_rdtsc();
    uint64_t w_now = cios_clock_gettime_ns();
    uint64_t m_delta = m_now - g_time_state.monotonic_ns;
    uint64_t w_delta = w_now - g_time_state.wall_ns;
    
    if (m_delta > w_delta) {
        g_time_state.drift_ns = m_delta - w_delta;
    } else {
        g_time_state.drift_ns = w_delta - m_delta;
    }
    
    g_time_state.monotonic_ns = m_now;
    g_time_state.wall_ns = w_now;
}
