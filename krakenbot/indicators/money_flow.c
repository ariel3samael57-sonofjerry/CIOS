/*
 * Chaikin Money Flow Indicator implementation for paper-only use in KrakenBot.
 *
 * This code is provided as-is and should not be used in production environments.
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#define MAX_PERIOD 14

double chaikin_money_flow(double *high, double *low, double *close, double *volume, int period) {
    if (period > MAX_PERIOD || period <= 0) {
        return NAN;
    }

    double typical_price[MAX_PERIOD];
    double money_flow_volume[MAX_PERIOD];
    double money_flow_sum = 0;
    double money_flow_avg = 0;

    // Calculate Typical Price
    for (int i = 0; i < period; i++) {
        typical_price[i] = (high[i] + low[i] + close[i]) / 3;
    }

    // Calculate Money Flow Volume
    for (int i = 0; i < period; i++) {
        money_flow_volume[i] = typical_price[i] * volume[i];
    }

    // Sum up Money Flow Volume
    for (int i = 0; i < period; i++) {
        money_flow_sum += money_flow_volume[i];
    }

    // Calculate Average Money Flow Volume
    money_flow_avg = money_flow_sum / period;

    return money_flow_avg;
}

int main() {
    double high[] = {100, 102, 101, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113};
    double low[] = {98, 99, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108};
    double close[] = {101, 100, 102, 101, 103, 102, 104, 103, 105, 104, 106, 105, 107, 106};
    double volume[] = {1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300};
    int period = 14;

    double result = chaikin_money_flow(high, low, close, volume, period);
    printf("Chaikin Money Flow: %f\n", result);

    return 0;
}
