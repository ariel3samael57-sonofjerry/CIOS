#include <stdint.h>
static int32_t gaps[8] = {120, -80, 45, -30, 200, -150, 60, -90};
int walkforward_gap_risk(void) {
    int32_t cum = 0, maxdd = 0;
    for (int i = 0; i < 8; i++) {
        cum += gaps[i];
        if (cum < maxdd) maxdd = cum;
    }
    return -maxdd;
}
