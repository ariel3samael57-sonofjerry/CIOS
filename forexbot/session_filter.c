#include <stdint.h>

static inline int in_london_ny_overlap(uint32_t hour_gmt) {
    return (hour_gmt >= 13) && (hour_gmt < 16);
}
