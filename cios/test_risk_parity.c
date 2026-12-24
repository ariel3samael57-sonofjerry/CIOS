#include "risk_parity.h"
#include <stdio.h>
#include <math.h>

int main(void) {
    Asset assets[2] = {
        {2.0, 0.0},
        {1.0, 0.0}
    };

    int ret = risk_parity_allocate(assets, 2);
    if (ret != 0) {
        printf("FAIL: allocation returned %d\n", ret);
        return 1;
    }

    if (fabs(assets[0].weight - 1.0/3.0) > 1e-9 || fabs(assets[1].weight - 2.0/3.0) > 1e-9) {
        printf("FAIL: weights incorrect: %f, %f\n", assets[0].weight, assets[1].weight);
        return 1;
    }

    printf("PASS\n");
    return 0;
}
