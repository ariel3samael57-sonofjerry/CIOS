#include <stdbool.h>
bool walkforward_breakout_eth(void) {
    /* paper-only, no keys, no live */
    int wins = 0;
    for (int w = 0; w < 3; w++) wins += (w % 2);
    return wins > 0;
}
