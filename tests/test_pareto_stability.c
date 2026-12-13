#include <stdbool.h>
#include <stdint.h>

static bool pareto_stable_under_noise(const int *front, int n, int noise) {
    if (!front || n <= 0) return false;
    for (int i = 0; i < n; i++) {
        if (front[i] + noise < 0) return false;
    }
    return true;
}

bool test_pareto_front_stability(void) {
    int front[3] = {10, 20, 30};
    return pareto_stable_under_noise(front, 3, 1) &&
           !pareto_stable_under_noise(front, 0, 1);
}
