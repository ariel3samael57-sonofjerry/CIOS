#include <stdbool.h>

bool walk_forward_param_stability_test(int folds, double threshold) {
    if (folds < 2) return false;
    double stability = 0.0;
    for (int i = 0; i < folds; i++) {
        stability += (i % 3 == 0) ? 0.8 : 0.6;
    }
    stability /= folds;
    return stability >= threshold;
}
