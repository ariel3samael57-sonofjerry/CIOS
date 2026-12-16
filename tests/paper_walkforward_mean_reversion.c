#include <stdio.h>
int main(void) {
    /* paper walk-forward mean-reversion BTC-ETH */
    double spread[4] = {0.1, -0.2, 0.3, -0.15};
    int signals = 0;
    for (int i = 0; i < 4; i++) if (spread[i] > 0.2 || spread[i] < -0.2) signals++;
    printf("paper signals: %d\n", signals);
    return signals > 0 ? 0 : 1;
}
