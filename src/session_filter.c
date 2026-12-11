#include <stdint.h>

int cios_session_filter(uint8_t hour, uint8_t start, uint8_t end) {
    if (start <= end) {
        return hour >= start && hour < end;
    }
    return hour >= start || hour < end;
}
