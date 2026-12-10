#include <stdint.h>

static int64_t mae_peak;
static int64_t mae_worst;

void mae_update(int64_t equity) {
    if (equity > mae_peak) mae_peak = equity;
    int64_t adv = mae_peak - equity;
    if (adv > mae_worst) mae_worst = adv;
}

int64_t mae_get(void) { return mae_worst; }
