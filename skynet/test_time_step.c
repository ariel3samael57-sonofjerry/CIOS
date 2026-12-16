#include "skynet.h"

int test_time_step_accuracy(void) {
    double dt = 0.001;
    double t = 0.0;
    for (int i = 0; i < 1000; i++) {
        t += dt;
    }
    return (t == 1.0) ? 0 : 1;
}
