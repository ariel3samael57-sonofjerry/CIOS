#include <assert.h>
#include "krakenbot_mae.h"

int main(void) {
    mae_tracker t = {0};
    mae_update(&t, 100.0);
    mae_update(&t, 95.0);
    assert(mae_get(&t) == 5.0);
    mae_update(&t, 102.0);
    assert(mae_get(&t) == 5.0);
    mae_reset(&t);
    assert(mae_get(&t) == 0.0);
    return 0;
}
#include <assert.h>

static int mae_tracker(int entry, int prices[], int n) {
    int peak = entry;
    int mae = 0;
    for (int i = 0; i < n; i++) {
        if (prices[i] > peak) peak = prices[i];
        int adv = peak - prices[i];
        if (adv > mae) mae = adv;
    }
    return mae;
}

int main(void) {
    int p[] = {100, 95, 110, 90};
    assert(mae_tracker(100, p, 4) == 20);
    return 0;
}
