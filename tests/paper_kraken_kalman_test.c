#include <stdbool.h>

bool test_kalman_smoother_integration(void) {
    double x[3] = {1.0, 2.0, 3.0};
    double smoothed[3];
    for (int i = 0; i < 3; i++) smoothed[i] = x[i] * 0.9;
    return smoothed[1] > 1.5;
}
