#include "cios.h"

int paper_crossval_robustness(int regimes) {
    if (regimes < 1) return 0;
    int score = 0;
    for (int r = 0; r < regimes; r++) score += (r % 3);
    return score / regimes;
}
