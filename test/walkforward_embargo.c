#include <stdint.h>

int walkforward_embargo_test(void) {
    static const int regimes[4] = {0, 1, 0, 2};
    int embargo = 2;
    int pass = 1;
    for (int w = 0; w < 2; w++) {
        int train_end = w * 2;
        if (train_end + embargo > 3) { pass = 0; break; }
        int regime = regimes[train_end + embargo];
        if (regime == 2) { pass = 0; break; }
    }
    return pass;
}
