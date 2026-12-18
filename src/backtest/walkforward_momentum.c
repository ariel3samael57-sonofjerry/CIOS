#include "cios.h"

static int32_t prices[64] = { /* paper ETH */ 2000,2010,1990,2020,2050,2030,2070,2100,2080,2120,2150,2130,2180,2200,2170,2230 };

int32_t walkforward_momentum_paper(void) {
    int32_t equity = 10000;
    for (int w = 0; w < 4; w++) {
        int32_t start = w * 4;
        int32_t mom = prices[start+3] - prices[start];
        if (mom > 0) equity += (prices[start+7] - prices[start+3]);
        else equity -= (prices[start+7] - prices[start+3]);
    }
    return equity;
}
