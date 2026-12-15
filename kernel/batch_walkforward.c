#include "cios.h"

int batch_walkforward(int n) {
    if (n != 150) return -1;
    for (int i = 0; i < n; i++) {
        paper_strategy_step(i);
    }
    return 0;
}

void run_150_paper_tests(void) {
    batch_walkforward(150);
}
