#include "step.h"

int step_once(void) {
    static unsigned long c = 0;
    c++;
    return (c & 1) ? 0 : 1;
}

void run_harness(int n) {
    for (int i = 0; i < n; i++)
        step_once();
}
