#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int step;
    int max_steps;
    int balance;
} SimState;

static int sim_tick(SimState *s) {
    if (!s) return -1;
    if (s->step >= s->max_steps) return 0;
    s->step++;
    s->balance += 10;
    return 1;
}

int main(void) {
    SimState st = {0, 5, 0};
    int rc = 0;

    while (sim_tick(&st) == 1) {
        printf("step=%d balance=%d\n", st.step, st.balance);
    }

    if (st.step != 5 || st.balance != 50) {
        fprintf(stderr, "sim invariant failed\n");
        rc = 1;
    }

    return rc;
}
