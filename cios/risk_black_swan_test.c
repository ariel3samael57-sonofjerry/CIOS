#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    double price;
    double stop_loss;
    double position_size;
    int triggered;
} RiskState;

void risk_init(RiskState *rs, double price, double stop_loss, double size) {
    rs->price = price;
    rs->stop_loss = stop_loss;
    rs->position_size = size;
    rs->triggered = 0;
}

int risk_check_stop(RiskState *rs, double new_price) {
    if (rs->triggered) return 1;
    if (new_price <= rs->stop_loss) {
        rs->triggered = 1;
        return 1;
    }
    rs->price = new_price;
    return 0;
}

double risk_pnl(RiskState *rs, double current_price) {
    if (rs->triggered) {
        return (rs->stop_loss - rs->price) * rs->position_size;
    }
    return (current_price - rs->price) * rs->position_size;
}

int main(void) {
    int failures = 0;

    // Test 1: Normal operation, no stop triggered
    {
        RiskState rs;
        risk_init(&rs, 100.0, 90.0, 10.0);
        
        int triggered = risk_check_stop(&rs, 95.0);
        if (triggered != 0) {
            printf("FAIL: Test 1 - Stop triggered at 95.0 (should be 0)\n");
            failures++;
        }
        
        double pnl = risk_pnl(&rs, 95.0);
        if (pnl != -50.0) {
            printf("FAIL: Test 1 - PnL expected -50.0, got %f\n", pnl);
            failures++;
        }
    }

    // Test 2: Black swan - price crashes below stop
    {
        RiskState rs;
        risk_init(&rs, 100.0, 90.0, 10.0);
        
        int triggered = risk_check_stop(&rs, 85.0);
        if (triggered != 1) {
            printf("FAIL: Test 2 - Stop not triggered at 85.0 (should be 1)\n");
            failures++;
        }
        
        double pnl = risk_pnl(&rs, 85.0);
        if (pnl != -100.0) {
            printf("FAIL: Test 2 - PnL expected -100.0, got %f\n", pnl);
            failures++;
        }
    }

    // Test 3: Black swan - price gaps through stop
    {
        RiskState rs;
        risk_init(&rs, 100.0, 90.0, 5.0);
        
        int triggered = risk_check_stop(&rs, 70.0);
        if (triggered != 1) {
            printf("FAIL: Test 3 - Stop not triggered at 70.0 (should be 1)\n");
            failures++;
        }
        
        double pnl = risk_pnl(&rs, 70.0);
        if (pnl != -50.0) {
            printf("FAIL: Test 3 - PnL expected -50.0, got %f\n", pnl);
            failures++;
        }
    }

    // Test 4: Stop already triggered, subsequent checks remain triggered
    {
        RiskState rs;
        risk_init(&rs, 100.0, 90.0, 10.0);
        
        risk_check_stop(&rs, 85.0);
        int triggered = risk_check_stop(&rs, 95.0);
        if (triggered != 1) {
            printf("FAIL: Test 4 - Stop state not persistent (should be 1)\n");
            failures++;
        }
    }

    // Test 5: Price exactly at stop loss
    {
        RiskState rs;
        risk_init(&rs, 100.0, 90.0, 10.0);
        
        int triggered = risk_check_stop(&rs, 90.0);
        if (triggered != 1) {
            printf("FAIL: Test 5 - Stop not triggered at exact stop price (should be 1)\n");
            failures++;
        }
    }

    // Test 6: Price above stop, no trigger
    {
        RiskState rs;
        risk_init(&rs, 100.0, 90.0, 10.0);
        
        int triggered = risk_check_stop(&rs, 90.1);
        if (triggered != 0) {
            printf("FAIL: Test 6 - Stop triggered above stop price (should be 0)\n");
            failures++;
        }
    }

    // Test 7: Black swan with large position
    {
        RiskState rs;
        risk_init(&rs, 1000.0, 950.0, 100.0);
        
        int triggered = risk_check_stop(&rs, 800.0);
        if (triggered != 1) {
            printf("FAIL: Test 7 - Stop not triggered at 800.0 (should be 1)\n");
            failures++;
        }
        
        double pnl = risk_pnl(&rs, 800.0);
        if (pnl != -5000.0) {
            printf("FAIL: Test 7 - PnL expected -5000.0, got %f\n", pnl);
            failures++;
        }
    }

    if (failures == 0) {
        printf("PASS: All black swan risk tests passed\n");
        return 0;
    } else {
        printf("FAIL: %d test(s) failed\n", failures);
        return 1;
    }
}
