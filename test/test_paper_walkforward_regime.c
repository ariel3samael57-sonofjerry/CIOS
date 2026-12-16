#include <stdbool.h>

bool test_paper_walkforward_regime(void) {
    /* paper-only walk-forward with regime filter */
    int regimes[3] = {0, 1, 0};
    double returns[3] = {0.01, -0.02, 0.03};
    double equity = 1.0;
    for (int i = 0; i < 3; i++) {
        if (regimes[i] == 0) equity *= (1.0 + returns[i]);
    }
    return equity > 1.0;
}

int main(void) {
    return test_paper_walkforward_regime() ? 0 : 1;
}
