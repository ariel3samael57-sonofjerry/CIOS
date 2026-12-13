#include <stdint.h>

int filter_session_hourly(uint32_t hour, uint32_t session_start, uint32_t session_end) {
    if (session_end > session_start) {
        return (hour >= session_start && hour < session_end);
    } else {
        return (hour >= session_start || hour < session_end);
    }
}
