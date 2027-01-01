#include <stdio.h>
#include <assert.h>
#include "sizing_kelly.c"

int main(void) {
    // Test 1: Standard Kelly
    cios_kelly_params_t p1 = {0.6, 100.0, 50.0, 1000.0};
    cios_kelly_result_t r1 = cios_kelly_fraction(&p1);
    assert(r1.valid);
    assert(r1.fraction > 0.0);
    assert(r1.fraction < 1.0);

    // Test 2: Negative edge (should be 0)
    cios_kelly_params_t p2 = {0.1, 100.0, 50.0, 1000.0};
    cios_kelly_result_t r2 = cios_kelly_fraction(&p2);
    assert(r2.valid);
    assert(r2.fraction == 0.0);

    // Test 3: Invalid bankroll
    cios_kelly_params_t p3 = {0.6, 100.0, 50.0, 0.0};
    cios_kelly_result_t r3 = cios_kelly_fraction(&p3);
    assert(!r3.valid);

    // Test 4: Null pointer
    cios_kelly_result_t r4 = cios_kelly_fraction(NULL);
    assert(!r4.valid);

    // Test 5: Win rate 1.0 (q=0, invalid)
    cios_kelly_params_t p5 = {1.0, 100.0, 50.0, 1000.0};
    cios_kelly_result_t r5 = cios_kelly_fraction(&p5);
    assert(!r5.valid);

    // Test 6: High win rate, high payout (should cap at 1.0 or be valid)
    cios_kelly_params_t p6 = {0.9, 1000.0, 1.0, 1000.0};
    cios_kelly_result_t r6 = cios_kelly_fraction(&p6);
    assert(r6.valid);
    assert(r6.fraction <= 1.0);

    printf("All Kelly sizing tests passed.\n");
    return 0;
}
