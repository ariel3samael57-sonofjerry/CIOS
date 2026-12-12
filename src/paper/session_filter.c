#include <stdint.h>

/* paper-only; no mainnet */
int cios_session_filter(uint8_t hour_utc, uint8_t region) {
    if (region == 1) return (hour_utc >= 0 && hour_utc < 9);   /* Asia */
    if (region == 2) return (hour_utc >= 7 && hour_utc < 16);  /* Europe */
    if (region == 3) return (hour_utc >= 13 && hour_utc < 22); /* US */
    return 0;
}
