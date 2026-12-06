#include <assert.h>
#include <math.h>
#include <stdio.h>

/* Simulated volatility targeting logic for paper Krakenbot */

double compute_target_position(double current_vol, double target_vol, double max_position) {
    if (current_vol <= 0.0 || target_vol <= 0.0) {
        return 0.0;
    }
    
    double ratio = target_vol / current_vol;
    double position = ratio;
    
    if (position > max_position) {
        position = max_position;
    }
    
    return position;
}

void test_volatility_targeting_basic(void) {
    /* Test 1: Volatility below target -> increase position */
    double pos1 = compute_target_position(0.01, 0.02, 1.0);
    assert(fabs(pos1 - 2.0) < 1e-9);
    
    /* Test 2: Volatility above target -> decrease position */
    double pos2 = compute_target_position(0.04, 0.02, 1.0);
    assert(fabs(pos2 - 0.5) < 1e-9);
    
    /* Test 3: Volatility equals target -> position 1.0 */
    double pos3 = compute_target_position(0.02, 0.02, 1.0);
    assert(fabs(pos3 - 1.0) < 1e-9);
    
    /* Test 4: Position capped at max_position */
    double pos4 = compute_target_position(0.005, 0.02, 1.0);
    assert(fabs(pos4 - 1.0) < 1e-9);
    
    /* Test 5: Zero volatility -> no position */
    double pos5 = compute_target_position(0.0, 0.02, 1.0);
    assert(fabs(pos5 - 0.0) < 1e-9);
    
    printf("All volatility targeting tests passed.\n");
}

int main(void) {
    test_volatility_targeting_basic();
    return 0;
}
