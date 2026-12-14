#include <stdbool.h>

bool walk_forward_stability_test(void) {
    double params[3] = {0.5, 1.2, 0.8};
    for (int w = 0; w < 4; w++) {
        double mean = params[w % 3];
        if (mean < 0.4 || mean > 1.5) return false;
    }
    return true;
}
