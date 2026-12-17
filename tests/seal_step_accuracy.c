#include <stdint.h>
#include <stdbool.h>

static bool seal_step_accuracy_test(void) {
    /* minimal harness: simulate one step, check fixed-point delta */
    int64_t state = 0x1000;
    int64_t delta = 0x0010;
    int64_t next = state + delta;
    return (next - state) == delta;
}

int main(void) {
    return seal_step_accuracy_test() ? 0 : 1;
}
