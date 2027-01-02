#include <stdio.h>
#include <stdlib.h>

static int run_loop(int limit) {
    int sum = 0;
    for (int i = 0; i < limit; i++) {
        sum += i;
    }
    return sum;
}

int main(void) {
    int failures = 0;

    if (run_loop(0) != 0) {
        printf("FAIL: loop limit 0 expected 0\n");
        failures++;
    }

    if (run_loop(1) != 0) {
        printf("FAIL: loop limit 1 expected 0\n");
        failures++;
    }

    if (run_loop(2) != 1) {
        printf("FAIL: loop limit 2 expected 1\n");
        failures++;
    }

    if (run_loop(10) != 45) {
        printf("FAIL: loop limit 10 expected 45\n");
        failures++;
    }

    if (run_loop(-1) != 0) {
        printf("FAIL: loop limit -1 expected 0\n");
        failures++;
    }

    if (failures == 0) {
        printf("PASS: all bytecode loop edge cases\n");
        return 0;
    }

    printf("FAIL: %d test(s) failed\n", failures);
    return 1;
}
