#include <stdio.h>
#include <stdlib.h>
#include <math.h>

static int ema_state_init(double *state, double alpha) {
    if (!state) return -1;
    *state = 0.0;
    return 0;
}

static double ema_update(double *state, double price, double alpha) {
    if (!state) return 0.0;
    *state = alpha * price + (1.0 - alpha) * (*state);
    return *state;
}

static int generate_synthetic_data(double *prices, int n) {
    if (!prices || n <= 0) return -1;
    double price = 100.0;
    for (int i = 0; i < n; i++) {
        prices[i] = price;
        price += (i % 10 == 0) ? 1.0 : -0.5;
    }
    return 0;
}

static int walkforward_ema_test(void) {
    const int N = 100;
    const int FAST_PERIOD = 5;
    const int SLOW_PERIOD = 20;
    const int WARMUP = SLOW_PERIOD;
    
    double *prices = (double *)malloc(N * sizeof(double));
    if (!prices) return -1;
    
    if (generate_synthetic_data(prices, N) != 0) {
        free(prices);
        return -1;
    }
    
    double alpha_fast = 2.0 / (FAST_PERIOD + 1.0);
    double alpha_slow = 2.0 / (SLOW_PERIOD + 1.0);
    
    double ema_fast = 0.0;
    double ema_slow = 0.0;
    
    int signals = 0;
    int last_signal = 0;
    
    for (int i = 0; i < N; i++) {
        ema_fast = ema_update(&ema_fast, prices[i], alpha_fast);
        ema_slow = ema_update(&ema_slow, prices[i], alpha_slow);
        
        if (i >= WARMUP) {
            int current_signal = (ema_fast > ema_slow) ? 1 : 0;
            if (current_signal != last_signal) {
                signals++;
                last_signal = current_signal;
            }
        }
    }
    
    free(prices);
    
    if (signals < 1) {
        fprintf(stderr, "FAIL: No crossover signals generated\n");
        return -1;
    }
    
    return 0;
}

static int test_ema_math(void) {
    double state = 0.0;
    double alpha = 0.5;
    
    ema_update(&state, 10.0, alpha);
    if (fabs(state - 5.0) > 1e-9) {
        fprintf(stderr, "FAIL: EMA math incorrect\n");
        return -1;
    }
    
    ema_update(&state, 20.0, alpha);
    if (fabs(state - 12.5) > 1e-9) {
        fprintf(stderr, "FAIL: EMA math incorrect\n");
        return -1;
    }
    
    return 0;
}

int main(void) {
    int failures = 0;
    
    if (test_ema_math() != 0) {
        failures++;
    }
    
    if (walkforward_ema_test() != 0) {
        failures++;
    }
    
    if (failures > 0) {
        fprintf(stderr, "FAILED: %d test(s) failed\n", failures);
        return 1;
    }
    
    printf("PASS: All EMA walkforward tests passed\n");
    return 0;
}
