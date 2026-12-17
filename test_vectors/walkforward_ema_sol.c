#include <stdint.h>
static int walkforward_ema_crossover(const double *closes, int n, int fast, int slow) {
    if (n < slow) return 0;
    double ema_f = closes[0], ema_s = closes[0];
    const double af = 2.0 / (fast + 1), as = 2.0 / (slow + 1);
    int cross = 0;
    for (int i = 1; i < n; ++i) {
        ema_f = closes[i] * af + ema_f * (1 - af);
        ema_s = closes[i] * as + ema_s * (1 - as);
        if (ema_f > ema_s && ema_f - ema_s > 0.0001) cross = 1;
    }
    return cross;
}
int main(void) { return walkforward_ema_crossover((double[]){1,2,3}, 3, 2, 3); }
