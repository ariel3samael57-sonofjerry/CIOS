#include <assert.h>
#include "cios_cost.h"

int main(void) {
    FeeTier tiers[] = {{0, 5}, {100, 3}, {1000, 1}};
    double cost = paper_turnover_cost(500, tiers, 3);
    assert(cost == 15.0);
    cost = paper_turnover_cost(2000, tiers, 3);
    assert(cost == 20.0);
    return 0;
}
