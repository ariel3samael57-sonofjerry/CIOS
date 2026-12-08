#include <stdint.h>

void forex_adversarial_backtest(void) {
    /* simulated hostile bots vs defense */
    (void)0;
}
/* freestanding C11 */
int run_adversarial_backtest(void) {
    /* hostile bots vs defense sim */
    volatile int price = 100;
    volatile int defense = 0;
    for (int i = 0; i < 1000; i++) {
        price += (i % 3) - 1;
        if (price < 90) defense++;
    }
    return defense;
}
