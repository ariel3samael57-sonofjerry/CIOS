#include "crossval.h"

int walkforward_eth(void) {
    param_t p = {0};
    p.window = 100;
    p.step = 20;
    for (int i = 0; i < 5; i++) {
        cv_run_paper("ETH", &p);
        p.ma_fast += 1;
        p.ma_slow += 2;
    }
    return 0;
}
