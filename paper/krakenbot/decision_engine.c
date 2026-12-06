#include <stdint.h>

static uint64_t session_start;

int krakenbot_time_filter(uint64_t now) {
    if (session_start == 0) session_start = now;
    return (now - session_start) < 3600000ULL;
}
