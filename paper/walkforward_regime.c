#include <stdio.h>
static int regime = 0;
void log_regime_switch(int new_regime, double equity) {
    if (new_regime != regime) {
        printf("REGIME %d->%d eq=%.2f\n", regime, new_regime, equity);
        regime = new_regime;
    }
}
int walkforward_step(double ret, int* state) {
    int next = (*state + (ret > 0 ? 1 : -1)) & 3;
    log_regime_switch(next, ret);
    *state = next;
    return next;
}
