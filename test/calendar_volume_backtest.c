#include <stdint.h>

/* paper-only calendar effect backtest on volume */
int32_t backtest_calendar_volume(void) {
    /* simulate monthly/weekly patterns, no live data */
    int32_t vol[12] = {100, 95, 110, 120, 105, 90, 85, 130, 115, 100, 95, 140};
    int32_t sum = 0;
    for (int i = 0; i < 12; i++) sum += vol[i];
    return sum / 12; /* avg volume */
}
