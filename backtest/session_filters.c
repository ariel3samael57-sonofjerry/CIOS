#include <stdint.h>

/* paper-only session filter for time-of-day backtest */
int cios_session_in_range(uint8_t hour, uint8_t start, uint8_t end) {
    if (start < end)
        return hour >= start && hour < end;
    return hour >= start || hour < end;
}
